"use client";

import { useCallback, useEffect, useMemo, useRef, useState, useSyncExternalStore } from "react";
import { useTranslations } from "next-intl";
import { AnimatePresence, animate, motion, useAnimate } from "framer-motion";
import { Link } from "@/i18n/navigation";
import { PER_DAY, TIME_LIMIT_S, dayNumber, promptsForDay, tierOf, type MouthfulPrompt, type Tier } from "@/lib/mouthful/bank";
import { matchAnswer } from "@/lib/mouthful/match";

type Result = { id: string; said: string | null; name: string | null; points: number; corrected: boolean };
type Phase = "intro" | "play" | "reveal" | "done";

const KEY = "mouthful:v1";
const TIER_STYLE: Record<Tier, string> = {
  common: "bg-warm-dim text-ink-soft",
  good: "bg-brand-soft text-brand",
  rare: "bg-accent/15 text-accent-dark",
  deep: "bg-ink text-warm",
};
const TIER_NUM: Record<Tier, string> = { common: "text-ink-soft", good: "text-brand", rare: "text-accent", deep: "text-ink" };

function load<T>(k: string): T | null {
  try { const v = localStorage.getItem(k); return v ? (JSON.parse(v) as T) : null; } catch { return null; }
}
function save(k: string, v: unknown) {
  try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* private mode: the game still plays */ }
  window.dispatchEvent(new Event(CHANGED));
}
// The day and anything saved exist only in the browser, so they are read as external stores: the server renders
// day 1 with nothing saved, and the browser fills in the real values without a mismatch.
const CHANGED = "mouthful:changed";
const subscribe = (cb: () => void) => { window.addEventListener(CHANGED, cb); window.addEventListener("storage", cb); return () => { window.removeEventListener(CHANGED, cb); window.removeEventListener("storage", cb); }; };
const raw = (k: string) => { try { return localStorage.getItem(k); } catch { return null; } };
const noop = () => () => {};

function CountUp({ to, className }: { to: number; className?: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    const c = animate(0, to, { duration: Math.min(1.2, 0.25 + to * 0.06), ease: "easeOut",
      onUpdate: (v) => { if (ref.current) ref.current.textContent = String(Math.round(v)); } });
    return () => c.stop();
  }, [to]);
  return <span ref={ref} className={className}>0</span>;
}

export default function Mouthful() {
  const t = useTranslations("Mouthful");
  const day = useSyncExternalStore(noop, () => dayNumber(), () => 1);
  const savedRaw = useSyncExternalStore(subscribe, () => raw(`${KEY}:day:${day}`), () => null);
  const streakRaw = useSyncExternalStore(subscribe, () => raw(`${KEY}:streak`), () => null);
  const saved = useMemo(() => { try { return savedRaw ? (JSON.parse(savedRaw) as Result[]) : null; } catch { return null; } }, [savedRaw]);
  const streak = useMemo(() => {
    try { const s = streakRaw ? (JSON.parse(streakRaw) as { last: number; streak: number }) : null; return s && s.last >= day - 1 ? s.streak : 0; }
    catch { return 0; }
  }, [streakRaw, day]);
  const prompts = useMemo(() => promptsForDay(day), [day]);
  const [phaseState, setPhase] = useState<Phase>("intro");
  // A game already finished today opens on its score.
  const phase: Phase = phaseState === "intro" && saved && saved.length === PER_DAY ? "done" : phaseState;
  const [i, setI] = useState(0);
  const [played, setResults] = useState<Result[]>([]);
  const results = phaseState === "intro" && saved ? saved : played;
  const [miss, setMiss] = useState("");
  const [left, setLeft] = useState(TIME_LIMIT_S);
  const [value, setValue] = useState("");
  const [copied, setCopied] = useState("");
  const [open, setOpen] = useState<string | null>(null);
  const [scope, shake] = useAnimate();
  const inputRef = useRef<HTMLInputElement>(null);
  const nextRef = useRef<HTMLButtonElement>(null);
  const endsAt = useRef(0);

  const finishPrompt = useCallback((r: Result) => {
    setResults((prev) => [...prev, r]);
    setPhase("reveal");
  }, []);

  // The clock.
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
    inputRef.current?.focus();
    return () => cancelAnimationFrame(raf);
  }, [phase, i, prompts, finishPrompt]);

  useEffect(() => { if (phase === "reveal") nextRef.current?.focus(); }, [phase]);

  const prompt: MouthfulPrompt | undefined = prompts[i];
  const current = results[i];
  const total = results.reduce((s, r) => s + r.points, 0);
  const deepest = prompt ? [...prompt.answers].sort((a, b) => b.points - a.points)[0] : null;

  function start() { setI(0); setResults([]); setValue(""); setMiss(""); setPhase("play"); }

  function submit(e: React.FormEvent) {
    e.preventDefault();
    if (phase !== "play" || !prompt) return;
    const raw = value.trim();
    if (!raw) return;
    const m = matchAnswer(prompt, raw);
    if (!m) {
      setMiss(t("notOnList"));
      shake(scope.current, { x: [0, -10, 9, -6, 4, 0] }, { duration: 0.35 });
      inputRef.current?.select();
      return;
    }
    setMiss("");
    finishPrompt({ id: prompt.id, said: raw, name: m.answer.name, points: m.answer.points, corrected: m.corrected });
  }

  function next() {
    if (i + 1 < prompts.length) { setI(i + 1); setValue(""); setMiss(""); setPhase("play"); return; }
    save(`${KEY}:day:${day}`, results);
    const s = load<{ last: number; streak: number }>(`${KEY}:streak`);
    const n = s && s.last === day - 1 ? s.streak + 1 : s && s.last === day ? s.streak : 1;
    save(`${KEY}:streak`, { last: day, streak: n });
    setPhase("done");
  }

  const tierCounts = results.reduce((acc, r) => { if (r.points) acc[tierOf(r.points)]++; return acc; },
    { common: 0, good: 0, rare: 0, deep: 0 } as Record<Tier, number>);
  const shareText = t("shareText", { day, total, deep: tierCounts.deep, rare: tierCounts.rare });

  async function copy() {
    try { await navigator.clipboard.writeText(shareText); setCopied(t("copied")); }
    catch { setCopied(t("copyFallback")); }
  }

  const low = left <= 8;

  return (
    <div className="flex flex-col gap-6">
      {/* Masthead */}
      <div className="flex flex-wrap items-end justify-between gap-3">
        <div>
          <p className="text-sm font-semibold text-brand">{t("kicker")}</p>
          <h1 className="font-serif text-5xl sm:text-6xl text-ink leading-none">Mouthful</h1>
        </div>
        <div className="flex items-center gap-2 text-sm text-ink-soft tabular-nums">
          <span className="rounded-full bg-warm-dim px-3 py-1">{t("day", { day })}</span>
          <span className="rounded-full bg-warm-dim px-3 py-1">{t("streak", { count: streak })}</span>
        </div>
      </div>

      <AnimatePresence mode="wait">
        {phase === "intro" && (
          <motion.section key="intro" initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -12 }}
            transition={{ duration: 0.35, ease: "easeOut" }}
            className="rounded-3xl border border-warm-dim bg-warm-dim/60 p-6 sm:p-9 flex flex-col gap-6">
            <h2 className="font-serif text-3xl sm:text-4xl text-ink leading-tight text-balance">{t("introTitle")}</h2>
            <p className="text-ink-soft text-lg leading-relaxed max-w-prose">{t("introBody", { seconds: TIME_LIMIT_S })}</p>
            {/* The scale, with real examples */}
            <div className="flex flex-col gap-2">
              <div className="grid grid-cols-4 gap-1.5 text-sm">
                {(["common", "good", "rare", "deep"] as Tier[]).map((tier, k) => (
                  <motion.div key={tier} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 + k * 0.07 }}
                    className={`rounded-2xl px-3 py-3 flex flex-col gap-0.5 ${TIER_STYLE[tier]}`}>
                    <span className="font-semibold">{t(`tier.${tier}`)}</span>
                    <span className="opacity-80 tabular-nums">{t(`tierRange.${tier}`)}</span>
                  </motion.div>
                ))}
              </div>
              <p className="text-sm text-ink-soft">{t("scaleExample")}</p>
            </div>
            <div className="flex flex-wrap items-center gap-4">
              <button type="button" onClick={start}
                className="rounded-full bg-brand px-7 py-3.5 text-lg font-semibold text-white hover:bg-brand-dark transition-colors">
                {t("start")}
              </button>
              <span className="text-sm text-ink-soft">{t("introFoot")}</span>
            </div>
          </motion.section>
        )}

        {(phase === "play" || phase === "reveal") && prompt && (
          <motion.section key={`q-${i}`} initial={{ opacity: 0, x: 24 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -24 }}
            transition={{ duration: 0.3, ease: "easeOut" }}
            className="rounded-3xl border border-warm-dim bg-warm p-6 sm:p-9 shadow-[0_18px_50px_-30px_rgba(13,115,119,0.45)] flex flex-col gap-6">
            {/* Progress and clock */}
            <div className="flex items-center justify-between gap-4">
              <div className="flex gap-1.5" aria-label={t("progress", { n: i + 1, of: prompts.length })}>
                {prompts.map((p, k) => (
                  <span key={p.id} className={`h-1.5 w-6 sm:w-8 rounded-full transition-colors duration-300 ${
                    k < i || (k === i && phase === "reveal") ? "bg-brand" : k === i ? "bg-ink" : "bg-warm-dim"}`} />
                ))}
              </div>
              <div className="flex items-baseline gap-3 tabular-nums">
                <span className="text-sm text-ink-soft">{t("pointsSoFar", { total })}</span>
                {phase === "play" && (
                  <span className={`font-serif text-2xl w-8 text-right transition-colors ${low ? "text-accent" : "text-ink"}`}>
                    {Math.ceil(left)}
                  </span>
                )}
              </div>
            </div>
            <div className="h-1.5 rounded-full bg-warm-dim overflow-hidden" aria-hidden>
              <div className={`h-full rounded-full transition-colors duration-300 ${low ? "bg-accent" : "bg-brand"}`}
                style={{ width: `${phase === "play" ? (left / TIME_LIMIT_S) * 100 : 0}%` }} />
            </div>

            <div className="flex flex-col gap-2">
              <p className="text-xs font-bold uppercase tracking-[0.14em] text-brand">
                {t("promptOf", { n: i + 1, of: prompts.length })} · {prompt.topic}
              </p>
              <h2 className="font-serif text-3xl sm:text-[2.6rem] leading-[1.08] text-ink text-balance">{prompt.prompt}</h2>
            </div>

            <AnimatePresence mode="wait">
              {phase === "play" ? (
                <motion.div key="ask" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0, y: -6 }} className="flex flex-col gap-2">
                  <form onSubmit={submit} className="flex gap-2" ref={scope}>
                    <input ref={inputRef} id="mouthful-answer" value={value} onChange={(e) => { setValue(e.target.value); if (miss) setMiss(""); }}
                      autoFocus autoComplete="off" autoCapitalize="off" spellCheck={false} enterKeyHint="go"
                      aria-label={t("answerLabel")} placeholder={t("placeholder")}
                      className="min-w-0 flex-1 rounded-2xl border-2 border-warm-dim bg-warm px-5 py-4 text-xl text-ink placeholder:text-ink-soft/60 focus:border-brand focus:outline-none transition-colors" />
                    <button type="submit" className="rounded-2xl bg-brand px-6 text-lg font-semibold text-white hover:bg-brand-dark transition-colors">
                      {t("answer")}
                    </button>
                  </form>
                  <p className="min-h-6 text-sm font-semibold text-accent" role="status" aria-live="polite">{miss}</p>
                </motion.div>
              ) : (
                current && (
                  <motion.div key="reveal" initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.3 }}
                    className="flex flex-col gap-4" aria-live="polite">
                    <div className="flex flex-wrap items-center gap-3">
                      <span className={`font-serif text-7xl leading-none tabular-nums ${current.points ? TIER_NUM[tierOf(current.points)] : "text-ink-soft"}`}>
                        +<CountUp to={current.points} />
                      </span>
                      {current.points > 0 ? (
                        <motion.span initial={{ scale: 0.6, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} transition={{ delay: 0.25, type: "spring", stiffness: 320, damping: 18 }}
                          className={`rounded-full px-3 py-1 text-sm font-bold ${TIER_STYLE[tierOf(current.points)]}`}>
                          {t(`tier.${tierOf(current.points)}`)}
                        </motion.span>
                      ) : (
                        <span className="rounded-full px-3 py-1 text-sm font-bold bg-warm-dim text-ink-soft">{t("timeUp")}</span>
                      )}
                    </div>
                    {current.name && (
                      <p className="text-lg text-ink">
                        <span className="font-semibold">{current.name}</span>
                        {current.corrected && <span className="text-ink-soft"> {t("corrected", { said: current.said ?? "" })}</span>}
                      </p>
                    )}
                    {(() => {
                      const a = prompt.answers.find((x) => x.name === current.name);
                      return a?.fact ? <p className="text-ink-soft leading-relaxed">{a.fact}</p> : null;
                    })()}
                    {deepest && deepest.name !== current.name && (
                      <p className="text-sm text-ink-soft">{t("deepest", { name: deepest.name, points: deepest.points })}</p>
                    )}
                    <button ref={nextRef} autoFocus type="button" onClick={next}
                      className="self-start rounded-full bg-ink px-6 py-3 font-semibold text-warm hover:opacity-90 transition-opacity">
                      {i + 1 < prompts.length ? t("next") : t("seeScore")}
                    </button>
                  </motion.div>
                )
              )}
            </AnimatePresence>
          </motion.section>
        )}

        {phase === "done" && (
          <motion.section key="done" initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.4 }}
            className="flex flex-col gap-6">
            <div className="rounded-3xl bg-brand p-6 sm:p-9 text-white flex flex-col gap-5 overflow-hidden relative">
              <p className="text-sm font-semibold opacity-80">{t("todayScore", { day })}</p>
              <div className="flex items-end gap-4">
                <CountUp to={total} className="font-serif text-8xl leading-none tabular-nums" />
                <span className="pb-3 opacity-80">{t("pointsOutOf", { max: prompts.reduce((s, p) => s + Math.max(...p.answers.map((a) => a.points)), 0) })}</span>
              </div>
              <div className="flex flex-wrap gap-2 text-sm">
                {(["deep", "rare", "good", "common"] as Tier[]).filter((tier) => tierCounts[tier] > 0).map((tier, k) => (
                  <motion.span key={tier} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 + k * 0.06 }}
                    className="rounded-full bg-white/15 px-3 py-1 tabular-nums">
                    {t("tierCount", { count: tierCounts[tier], tier: t(`tier.${tier}`) })}
                  </motion.span>
                ))}
              </div>
              <div className="flex flex-wrap items-center gap-3">
                <button type="button" onClick={copy} className="rounded-full bg-white text-brand px-5 py-2.5 font-semibold hover:bg-white/90 transition-colors">
                  {t("copy")}
                </button>
                <span className="text-sm opacity-90" role="status">{copied}</span>
              </div>
              <p className="text-sm opacity-80 select-all">{shareText}</p>
            </div>

            <div className="flex flex-col gap-3">
              <h2 className="font-serif text-2xl text-ink">{t("reviewTitle")}</h2>
              {prompts.map((p, k) => {
                const r = results.find((x) => x.id === p.id);
                const isOpen = open === p.id;
                return (
                  <motion.div key={p.id} initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 + k * 0.05 }}
                    className="rounded-2xl border border-warm-dim bg-warm">
                    <button type="button" onClick={() => setOpen(isOpen ? null : p.id)} aria-expanded={isOpen}
                      className="w-full text-left p-5 flex items-start gap-4">
                      <span className={`font-serif text-3xl w-10 shrink-0 tabular-nums ${r && r.points ? TIER_NUM[tierOf(r.points)] : "text-ink-soft"}`}>
                        {r ? r.points : 0}
                      </span>
                      <span className="flex-1 min-w-0">
                        <span className="block text-ink font-semibold leading-snug">{p.prompt}</span>
                        <span className="block text-sm text-ink-soft">{r?.name ? t("youSaid", { name: r.name }) : t("noAnswer")}</span>
                      </span>
                      <span className={`text-brand text-xl transition-transform duration-300 ${isOpen ? "rotate-45" : ""}`} aria-hidden>+</span>
                    </button>
                    <AnimatePresence initial={false}>
                      {isOpen && (
                        <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: "auto", opacity: 1 }} exit={{ height: 0, opacity: 0 }}
                          transition={{ duration: 0.3, ease: "easeOut" }} className="overflow-hidden">
                          <ul className="px-5 pb-2 flex flex-col gap-2">
                            {[...p.answers].sort((a, b) => a.points - b.points).map((a) => (
                              <li key={a.name} className={`grid grid-cols-[2.5rem_minmax(0,1fr)] gap-3 rounded-xl px-2 py-1.5 ${r?.name === a.name ? "bg-brand-soft" : ""}`}>
                                <span className={`font-serif text-xl text-right tabular-nums ${TIER_NUM[tierOf(a.points)]}`}>{a.points}</span>
                                <span className="text-sm text-ink-soft leading-relaxed"><span className="font-semibold text-ink">{a.name}</span>{a.fact ? `. ${a.fact}` : ""}</span>
                              </li>
                            ))}
                          </ul>
                          <p className="px-5 pb-5 text-xs text-ink-soft">{t("source", { source: p.source })}</p>
                        </motion.div>
                      )}
                    </AnimatePresence>
                  </motion.div>
                );
              })}
            </div>

            <div className="rounded-3xl border border-warm-dim p-6 flex flex-col gap-3">
              <p className="font-serif text-2xl text-ink">{t("comeBack")}</p>
              <p className="text-ink-soft">{t("disclaimer")}</p>
              <div className="flex flex-wrap gap-3">
                <Link href="/screener" className="rounded-full bg-brand px-5 py-2.5 font-semibold text-white hover:bg-brand-dark transition-colors">{t("ctaScreener")}</Link>
                <Link href="/interactive/habits" className="rounded-full border border-brand/40 px-5 py-2.5 font-semibold text-brand hover:bg-brand-soft transition-colors">{t("ctaHabits")}</Link>
              </div>
            </div>
          </motion.section>
        )}
      </AnimatePresence>
    </div>
  );
}
