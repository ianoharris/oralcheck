"use client";

import { useCallback, useEffect, useMemo, useRef, useState, useSyncExternalStore } from "react";
import { useLocale, useTranslations } from "next-intl";
import { AnimatePresence, animate, motion, useAnimate } from "framer-motion";
import { CaretDown } from "@phosphor-icons/react";
import { Link } from "@/i18n/navigation";
import { PER_DAY, TIME_LIMIT_S, dayNumber, promptsForDay, tierOf, type MouthfulPrompt, type Tier } from "@/lib/mouthful/bank";
import { localize } from "@/lib/mouthful/localize";
import { matchAnswer } from "@/lib/mouthful/match";
import { livePoints, type Counts } from "@/lib/mouthful/scoring";
import Probe from "./Probe";

type Result = { id: string; said: string | null; name: string | null; points: number; corrected: boolean };
type Phase = "intro" | "play" | "reveal" | "done";

const KEY = "mouthful:v2";
const EASE = [0.22, 1, 0.36, 1] as const;
const CHANGED = "mouthful:changed";

// The day and anything saved exist only in the browser, so they are read as external stores: the server renders
// day 1 with nothing saved and the browser fills in the real values without a hydration mismatch.
const subscribe = (cb: () => void) => {
  window.addEventListener(CHANGED, cb); window.addEventListener("storage", cb);
  return () => { window.removeEventListener(CHANGED, cb); window.removeEventListener("storage", cb); };
};
const raw = (k: string) => { try { return localStorage.getItem(k); } catch { return null; } };
const noop = () => () => {};
function save(k: string, v: unknown) {
  try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode: the game still plays */ }
  window.dispatchEvent(new Event(CHANGED));
}
function parse<T>(s: string | null): T | null { try { return s ? (JSON.parse(s) as T) : null; } catch { return null; } }

function CountUp({ to, className }: { to: number; className?: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const c = animate(0, to, { duration: Math.min(1, 0.3 + to * 0.06), ease: EASE,
      onUpdate: (v) => { if (ref.current) ref.current.textContent = String(Math.round(v)); } });
    return () => c.stop();
  }, [to]);
  return <span ref={ref} className={className}>0</span>;
}

export default function Mouthful() {
  const t = useTranslations("Mouthful");
  const locale = useLocale();
  const day = useSyncExternalStore(noop, () => dayNumber(), () => 1);
  const savedRaw = useSyncExternalStore(subscribe, () => raw(`${KEY}:${locale}:day:${day}`), () => null);
  const streakRaw = useSyncExternalStore(subscribe, () => raw(`${KEY}:streak`), () => null);
  const saved = useMemo(() => parse<Result[]>(savedRaw), [savedRaw]);
  const streak = useMemo(() => {
    const s = parse<{ last: number; streak: number }>(streakRaw);
    return s && s.last >= day - 1 ? s.streak : 0;
  }, [streakRaw, day]);

  const prompts = useMemo(() => localize(promptsForDay(day), locale), [day, locale]);
  const [counts, setCounts] = useState<Record<string, Counts>>({});
  const points = useMemo(() => Object.fromEntries(prompts.map((p) => {
    const byKey = livePoints({ ...p, answers: p.answers.map((a) => ({ ...a, name: a.key ?? a.name })) }, counts[p.id]);
    return [p.id, Object.fromEntries(p.answers.map((a) => [a.name, byKey[a.key ?? a.name] ?? a.points]))];
  })) as Record<string, Record<string, number>>, [prompts, counts]);

  const [phaseState, setPhase] = useState<Phase>("intro");
  const phase: Phase = phaseState === "intro" && saved && saved.length === PER_DAY ? "done" : phaseState;
  const [i, setI] = useState(0);
  const [played, setPlayed] = useState<Result[]>([]);
  const results = phaseState === "intro" && saved ? saved : played;
  const [miss, setMiss] = useState("");
  const [left, setLeft] = useState(TIME_LIMIT_S);
  const [value, setValue] = useState("");
  const [copied, setCopied] = useState("");
  const [open, setOpen] = useState<string | null>(null);
  const [scope, shake] = useAnimate();
  const endsAt = useRef(0);

  const finishPrompt = useCallback((r: Result) => { setPlayed((prev) => [...prev, r]); setPhase("reveal"); }, []);

  // The clock: the probe drains over 30 seconds.
  useEffect(() => {
    if (phase !== "play") return;
    endsAt.current = performance.now() + TIME_LIMIT_S * 1000;
    let raf = 0;
    const tick = () => {
      const s = Math.max(0, (endsAt.current - performance.now()) / 1000);
      setLeft(s);
      if (s <= 0) { finishPrompt({ id: prompts[i].id, said: null, name: null, points: 0, corrected: false }); return; }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, [phase, i, prompts, finishPrompt]);

  const prompt: MouthfulPrompt | undefined = prompts[i];
  const current = results[i];
  const total = results.reduce((s, r) => s + r.points, 0);
  const deepest = prompt ? [...prompt.answers].sort((a, b) => (points[prompt.id]?.[b.name] ?? b.points) - (points[prompt.id]?.[a.name] ?? a.points))[0] : null;
  const ptsOf = (p: MouthfulPrompt, name: string) => points[p.id]?.[name] ?? p.answers.find((a) => a.name === name)?.points ?? 0;
  const maxTotal = prompts.reduce((s, p) => s + Math.max(...p.answers.map((a) => ptsOf(p, a.name))), 0);

  function start() {
    setI(0); setPlayed([]); setValue(""); setMiss(""); setPhase("play");
    // Live points from everyone's answers; until they arrive (or if the tally is off) the hand-set points stand.
    fetch(`/api/mouthful?locale=${locale}&ids=${prompts.map((p) => p.id).join(",")}`)
      .then((r) => (r.ok ? r.json() : null))
      .then((d: { counts?: Record<string, Counts> } | null) => { if (d?.counts) setCounts(d.counts); })
      .catch(() => {});
  }

  function submit(e: React.FormEvent) {
    e.preventDefault();
    if (phase !== "play" || !prompt) return;
    const typed = value.trim();
    if (!typed) return;
    const m = matchAnswer(prompt, typed);
    if (!m) {
      setMiss(t("notOnList"));
      shake(scope.current, { x: [0, -6, 6, -3, 0] }, { duration: 0.3, ease: "easeOut" });
      return;
    }
    setMiss("");
    finishPrompt({ id: prompt.id, said: typed, name: m.answer.name, points: ptsOf(prompt, m.answer.name), corrected: m.corrected });
    fetch("/api/mouthful", { method: "POST", headers: { "content-type": "application/json" },
      body: JSON.stringify({ locale, promptId: prompt.id, answer: m.answer.key ?? m.answer.name }) }).catch(() => {});
  }

  function next() {
    if (i + 1 < prompts.length) { setI(i + 1); setValue(""); setMiss(""); setPhase("play"); return; }
    save(`${KEY}:${locale}:day:${day}`, played);
    const s = parse<{ last: number; streak: number }>(raw(`${KEY}:streak`));
    const n = s && s.last === day - 1 ? s.streak + 1 : s && s.last === day ? s.streak : 1;
    save(`${KEY}:streak`, { last: day, streak: n });
    setPhase("done");
  }

  const tierCounts = results.reduce((acc, r) => { if (r.points) acc[tierOf(r.points)]++; return acc; },
    { common: 0, good: 0, rare: 0, deep: 0 } as Record<Tier, number>);
  const shareText = t("shareText", { day, total, deep: tierCounts.deep, rare: tierCounts.rare });
  async function copy() {
    try { await navigator.clipboard.writeText(shareText); setCopied(t("copied")); } catch { setCopied(t("copyFallback")); }
  }

  const low = left <= 8;
  const example = [{ w: t("exampleTongue"), p: 1 }, { w: t("exampleGingiva"), p: 7 }, { w: t("exampleOropharynx"), p: 9 }];

  return (
    <div className="flex flex-col gap-8">
      <header className="flex flex-col gap-2">
        <h1 className="font-serif text-5xl sm:text-6xl leading-none tracking-[-0.02em] text-ink">Mouthful</h1>
        <p className="text-sm text-ink-soft tabular-nums">
          {t("day", { day })}<span aria-hidden> · </span>{t("streak", { count: streak })}
        </p>
      </header>

      <AnimatePresence mode="wait" initial={false}>
        {phase === "intro" && (
          <motion.section key="intro" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            transition={{ duration: 0.3, ease: EASE }} className="flex flex-col gap-8">
            <div className="flex flex-col gap-3 max-w-xl">
              <h2 className="font-serif text-3xl sm:text-4xl leading-tight text-ink text-balance">{t("introTitle")}</h2>
              <p className="text-lg leading-relaxed text-ink-soft">{t("introBody", { seconds: TIME_LIMIT_S })}</p>
            </div>
            <figure className="rounded-2xl border border-ink/[0.08] bg-warm-dim/50 p-6 flex flex-col gap-5">
              <figcaption className="text-sm text-ink-soft">{t("scaleExample")}</figcaption>
              <div className="flex flex-col gap-4">
                {example.map(({ w, p }) => (
                  <div key={w} className="grid grid-cols-[7.5rem_minmax(0,1fr)_2rem] items-center gap-4">
                    <span className="text-ink">{w}</span>
                    <Probe value={p} ticks={false} label={`${w}: ${p}`} />
                    <span className="font-mono text-sm text-ink tabular-nums text-right">{p}</span>
                  </div>
                ))}
              </div>
            </figure>
            <div className="flex flex-wrap items-center gap-x-6 gap-y-3">
              <button type="button" onClick={start}
                className="h-12 rounded-[10px] bg-brand px-6 font-semibold text-white transition-colors hover:bg-brand-dark active:scale-[0.98]">
                {t("start")}
              </button>
              <p className="text-sm text-ink-soft max-w-sm">{t("introFoot")}</p>
            </div>
          </motion.section>
        )}

        {(phase === "play" || phase === "reveal") && prompt && (
          <motion.section key={`q-${i}`} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            transition={{ duration: 0.25, ease: EASE }}
            className="rounded-2xl border border-ink/[0.08] bg-warm p-6 sm:p-8 flex flex-col gap-8">
            <div className="flex items-center justify-between gap-4 text-sm text-ink-soft tabular-nums">
              <span>{t("promptOf", { n: i + 1, of: prompts.length })}<span aria-hidden> · </span>{prompt.topic}</span>
              <span>{t("pointsSoFar", { total })}</span>
            </div>

            <h2 className="font-serif text-3xl sm:text-4xl leading-[1.1] text-ink text-balance">{prompt.prompt}</h2>

            {phase === "play" ? (
              <div className="flex flex-col gap-6">
                <form onSubmit={submit} className="flex gap-2" ref={scope}>
                  <input id="mouthful-answer" value={value} onChange={(e) => { setValue(e.target.value); if (miss) setMiss(""); }}
                    autoFocus autoComplete="off" autoCapitalize="off" spellCheck={false} enterKeyHint="go"
                    aria-label={t("answerLabel")} placeholder={t("placeholder")}
                    className="h-14 min-w-0 flex-1 rounded-[10px] border border-ink/[0.12] bg-warm px-4 text-xl text-ink placeholder:text-ink-soft/70 transition-colors focus:border-brand focus:outline-none" />
                  <button type="submit" className="h-14 rounded-[10px] bg-brand px-6 font-semibold text-white transition-colors hover:bg-brand-dark active:scale-[0.98]">
                    {t("answer")}
                  </button>
                </form>
                <p className="-mt-3 min-h-5 text-sm text-accent-dark" role="status" aria-live="polite">{miss}</p>
                <div className="flex flex-col gap-2">
                  <Probe value={(left / TIME_LIMIT_S) * 10} tone={low ? "accent" : "brand"} ticks={false} instant label={t("timeLeft", { s: Math.ceil(left) })} />
                  <p className={`font-mono text-xs tabular-nums transition-colors ${low ? "text-accent-dark" : "text-ink-soft"}`}>{t("secondsLeft", { s: Math.ceil(left) })}</p>
                </div>
              </div>
            ) : current && (
              <motion.div initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.3, ease: EASE }}
                className="flex flex-col gap-6" aria-live="polite">
                <div className="flex items-end gap-4">
                  <span className="font-serif text-7xl leading-none text-ink tabular-nums">+<CountUp to={current.points} /></span>
                  <span className="pb-2 text-ink-soft">{current.points ? t(`tier.${tierOf(current.points)}`) : t("timeUp")}</span>
                </div>
                <Probe value={current.points} tone={current.points >= 8 ? "ink" : "brand"} label={t("depth", { n: current.points })} />
                <div className="flex flex-col gap-2">
                  {current.name && (
                    <p className="text-lg text-ink">
                      <span className="font-semibold">{current.name}</span>
                      {current.corrected && <span className="text-ink-soft"> {t("corrected", { said: current.said ?? "" })}</span>}
                    </p>
                  )}
                  {(() => { const a = prompt.answers.find((x) => x.name === current.name); return a?.fact ? <p className="leading-relaxed text-ink-soft max-w-prose">{a.fact}</p> : null; })()}
                  {deepest && deepest.name !== current.name && (
                    <p className="text-sm text-ink-soft">{t("deepest", { name: deepest.name, points: ptsOf(prompt, deepest.name) })}</p>
                  )}
                </div>
                <button autoFocus type="button" onClick={next}
                  className="self-start h-11 rounded-[10px] bg-brand px-5 font-semibold text-white transition-colors hover:bg-brand-dark active:scale-[0.98]">
                  {i + 1 < prompts.length ? t("next") : t("seeScore")}
                </button>
              </motion.div>
            )}
          </motion.section>
        )}

        {phase === "done" && (
          <motion.section key="done" initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.35, ease: EASE }}
            className="flex flex-col gap-10">
            {/* The score as a gum chart: one probe per prompt */}
            <div className="rounded-2xl border border-ink/[0.08] bg-warm p-6 sm:p-8 flex flex-col gap-8">
              <div className="flex flex-wrap items-end justify-between gap-4">
                <div className="flex flex-col gap-1">
                  <p className="text-sm text-ink-soft">{t("todayScore", { day })}</p>
                  <p className="flex items-baseline gap-3">
                    <CountUp to={total} className="font-serif text-7xl leading-none text-ink tabular-nums" />
                    <span className="text-ink-soft">{t("pointsOutOf", { max: maxTotal })}</span>
                  </p>
                </div>
                <p className="text-sm text-ink-soft tabular-nums">
                  {(["deep", "rare", "good", "common"] as Tier[]).filter((x) => tierCounts[x] > 0)
                    .map((x) => t("tierCount", { count: tierCounts[x], tier: t(`tier.${x}`) })).join(" · ")}
                </p>
              </div>
              <div className="grid grid-cols-7 gap-2 sm:gap-4" aria-label={t("chartLabel")}>
                {prompts.map((p, k) => {
                  const r = results.find((x) => x.id === p.id);
                  return (
                    <div key={p.id} className="flex flex-col items-center gap-2">
                      <span className="font-mono text-sm text-ink tabular-nums">{r?.points ?? 0}</span>
                      <div className="h-32 sm:h-40"><Probe vertical value={r?.points ?? 0} tone={(r?.points ?? 0) >= 8 ? "ink" : "brand"} label={`${k + 1}: ${r?.points ?? 0}`} /></div>
                      <span className="font-mono text-xs text-ink-soft">{k + 1}</span>
                    </div>
                  );
                })}
              </div>
              <div className="flex flex-col gap-2 border-t border-ink/[0.08] pt-6">
                <p className="text-sm text-ink select-all">{shareText}</p>
                <div className="flex items-center gap-4">
                  <button type="button" onClick={copy}
                    className="h-10 rounded-[10px] border border-ink/[0.12] bg-warm-dim/60 px-4 text-sm font-semibold text-ink transition-colors hover:bg-warm-dim">
                    {t("copy")}
                  </button>
                  <span className="text-sm text-ink-soft" role="status">{copied}</span>
                </div>
              </div>
            </div>

            <div className="flex flex-col gap-3">
              <h2 className="font-serif text-2xl text-ink">{t("reviewTitle")}</h2>
              <div className="flex flex-col divide-y divide-ink/[0.08] rounded-2xl border border-ink/[0.08]">
                {prompts.map((p) => {
                  const r = results.find((x) => x.id === p.id);
                  const isOpen = open === p.id;
                  return (
                    <div key={p.id}>
                      <button type="button" onClick={() => setOpen(isOpen ? null : p.id)} aria-expanded={isOpen}
                        className="w-full text-left px-5 py-4 grid grid-cols-[2rem_minmax(0,1fr)_1rem] items-start gap-4 transition-colors hover:bg-warm-dim/40">
                        <span className="font-mono text-ink tabular-nums">{r ? r.points : 0}</span>
                        <span className="flex flex-col gap-0.5">
                          <span className="text-ink leading-snug">{p.prompt}</span>
                          <span className="text-sm text-ink-soft">{r?.name ? t("youSaid", { name: r.name }) : t("noAnswer")}</span>
                        </span>
                        <CaretDown size={16} weight="regular" aria-hidden className={`mt-1 text-ink-soft transition-transform duration-200 ${isOpen ? "rotate-180" : ""}`} />
                      </button>
                      <AnimatePresence initial={false}>
                        {isOpen && (
                          <motion.div initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
                            transition={{ duration: 0.2, ease: EASE }} className="px-5 pb-5">
                            <ul className="flex flex-col gap-2">
                              {[...p.answers].sort((a, b) => ptsOf(p, a.name) - ptsOf(p, b.name)).map((a) => (
                                <li key={a.name} className={`grid grid-cols-[2rem_minmax(0,1fr)] gap-4 rounded-lg py-1 text-sm ${r?.name === a.name ? "bg-brand-soft -mx-2 px-2" : ""}`}>
                                  <span className="font-mono text-ink tabular-nums">{ptsOf(p, a.name)}</span>
                                  <span className="leading-relaxed text-ink-soft"><span className="text-ink">{a.name}</span>{a.fact ? `. ${a.fact}` : ""}</span>
                                </li>
                              ))}
                            </ul>
                            <p className="mt-4 text-xs text-ink-soft">{t("source", { source: p.source })}</p>
                          </motion.div>
                        )}
                      </AnimatePresence>
                    </div>
                  );
                })}
              </div>
            </div>

            <div className="flex flex-col gap-4">
              <p className="font-serif text-2xl text-ink">{t("comeBack")}</p>
              <p className="text-ink-soft max-w-prose">{t("disclaimer")}</p>
              <div className="flex flex-wrap gap-3">
                <Link href="/screener" className="h-11 inline-flex items-center rounded-[10px] bg-accent px-5 font-semibold text-white transition-colors hover:bg-accent-dark">{t("ctaScreener")}</Link>
                <Link href="/interactive" className="h-11 inline-flex items-center rounded-[10px] border border-ink/[0.12] px-5 font-semibold text-ink transition-colors hover:bg-warm-dim/60">{t("ctaMore")}</Link>
              </div>
            </div>
          </motion.section>
        )}
      </AnimatePresence>
    </div>
  );
}
