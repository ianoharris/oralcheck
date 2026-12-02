"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { useLocale, useTranslations } from "next-intl";
import { AnimatePresence, animate, motion } from "framer-motion";
import { Link } from "@/i18n/navigation";
import {
  ALCOHOL_PER_DRINK_L, CAN_HEIGHT_M, CIGARETTE_LENGTH_M, DRINK_BANDS, HABITS, HABIT_ODDS, HABIT_ODDS_SOURCE, HABIT_SPEC,
  HEAVY_SMOKING_PER_DAY, LANDMARKS, MOUTH_SOURCES, SMOKE_BANDS, WEEKS_PER_YEAR, drinkBand, smokeBand,
  type DrinkBand, type HabitKind, type SmokeBand,
} from "@/lib/habitOdds";
import { ICON } from "./HabitIcons";

const EASE = [0.22, 1, 0.36, 1] as const;
const MAX_MARKS: Record<HabitKind, number> = { drinks: 240, cigs: 120, vapes: 170, dip: 130, pouches: 170 };
const STEPS = ["tab", "pile", "mouth", "research"] as const;
type Step = (typeof STEPS)[number];

type Habit = { on: boolean; perWeek: number; start: number; price: number };
const START: Record<HabitKind, Habit> = {
  drinks: { on: true, perWeek: 12, start: 19, price: HABIT_SPEC.drinks.price },
  cigs: { on: true, perWeek: 35, start: 18, price: HABIT_SPEC.cigs.price },
  vapes: { on: false, perWeek: 3, start: 17, price: HABIT_SPEC.vapes.price },
  dip: { on: false, perWeek: 2, start: 17, price: HABIT_SPEC.dip.price },
  pouches: { on: false, perWeek: 40, start: 20, price: HABIT_SPEC.pouches.price },
};

function useFmt(locale: string) {
  return useMemo(() => {
    const whole = new Intl.NumberFormat(locale, { maximumFractionDigits: 0 });
    const one = new Intl.NumberFormat(locale, { maximumFractionDigits: 1 });
    const money = new Intl.NumberFormat(locale, { style: "currency", currency: "USD", maximumFractionDigits: 0 });
    return {
      whole: (n: number) => whole.format(Math.round(n)),
      one: (n: number) => (n >= 10 ? whole.format(Math.round(n)) : one.format(n)),
      money: (n: number) => money.format(Math.round(n)),
    };
  }, [locale]);
}

function Tween({ value, format }: { value: number; format: (n: number) => string }) {
  const ref = useRef<HTMLSpanElement>(null);
  const from = useRef(0);
  useEffect(() => {
    const c = animate(from.current, value, { duration: 0.7, ease: EASE, onUpdate: (v) => { if (ref.current) ref.current.textContent = format(v); } });
    from.current = value;
    return () => c.stop();
  }, [value, format]);
  return <span ref={ref}>{format(value)}</span>;
}

function Icon({ kind, scale = 1 }: { kind: HabitKind; scale?: number }) {
  const i = ICON[kind];
  return <span aria-hidden className="inline-block shrink-0 bg-no-repeat bg-contain" style={{ width: i.w * scale, height: i.h * scale, backgroundImage: i.bg }} />;
}

function pileUnit(kind: HabitKind, total: number) {
  const units = HABIT_SPEC[kind].units;
  return units.find((u) => total / u <= MAX_MARKS[kind]) ?? units[units.length - 1];
}

/** One pile: objects drawn, one per `unit`, dropping in with a short stagger. Objects past `split` (the years still
 * to come, in the By 60 view) are drawn lighter so the pile visibly grows from what is already there. */
function Pile({ kind, total, unit, split, cap }: { kind: HabitKind; total: number; unit: number; split?: number; cap: number }) {
  const n = Math.min(cap, Math.ceil(total / unit - 1e-9));
  const i = ICON[kind];
  const s = kind === "cigs" ? 1.25 : 1.15;
  const cut = split ?? n;
  return (
    <div className={`flex flex-wrap ${kind === "cigs" ? "gap-x-1.5 gap-y-2" : "gap-1.5"}`} aria-hidden>
      {Array.from({ length: n }, (_, k) => (
        // The wrapper carries the lighter shade: the drop-in animation sets the item's own opacity.
        <span key={k} className="block" style={{ opacity: k < cut ? 1 : 0.4 }}>
          <span className="pile-item block bg-no-repeat bg-contain"
            style={{ width: i.w * s, height: i.h * s, backgroundImage: i.bg,
              ["--d" as string]: `${k < cut ? Math.min(k * 3, 450) : 450 + Math.min((k - cut) * 3, 900)}ms` }} />
        </span>
      ))}
    </div>
  );
}

/**
 * A number box you can clear and retype: what you type is kept as text while you edit, and the value is checked
 * (clamped to min..max) when you leave the box or press Enter. Fixes the box snapping back to its minimum mid-typing.
 */
function NumberBox({ id, value, min, max, decimals = false, onCommit, className }: {
  id: string; value: number; min: number; max: number; decimals?: boolean; onCommit: (v: number) => void; className?: string;
}) {
  const [draft, setDraft] = useState<string | null>(null);
  const commit = () => {
    if (draft === null) return;
    const v = decimals ? parseFloat(draft) : parseInt(draft, 10);
    if (!Number.isNaN(v)) onCommit(Math.max(min, Math.min(max, v)));
    setDraft(null);
  };
  return (
    <input id={id} type="text" inputMode={decimals ? "decimal" : "numeric"} value={draft ?? String(value)}
      onFocus={(e) => e.currentTarget.select()}
      onChange={(e) => setDraft(e.target.value.replace(decimals ? /[^0-9.]/g : /[^0-9]/g, ""))}
      onBlur={commit} onKeyDown={(e) => { if (e.key === "Enter") { commit(); e.currentTarget.blur(); } }}
      className={className} />
  );
}

const btnInk = "h-11 inline-flex items-center rounded-[10px] bg-brand px-5 font-semibold text-white transition-colors hover:bg-brand-dark disabled:opacity-40 disabled:hover:bg-brand";
const btnQuiet = "h-11 inline-flex items-center rounded-[10px] border border-ink/[0.12] px-5 font-semibold text-ink transition-colors hover:bg-warm-dim/60";

export default function HabitCounter() {
  const t = useTranslations("Habits");
  const locale = useLocale();
  const fmt = useFmt(locale);
  const top = useRef<HTMLDivElement>(null);
  const [age, setAge] = useState(28);
  const [habits, setHabits] = useState(START);
  const [example, setExample] = useState(true);
  const [picked, setPicked] = useState<[SmokeBand, DrinkBand] | null>(null);
  const [view, setView] = useState<"now" | "sixty">("now");
  const [step, setStep] = useState<Step>("tab");
  const [focus, setFocus] = useState<HabitKind | null>(null);

  const set = (k: HabitKind, patch: Partial<Habit>) => { setHabits((h) => ({ ...h, [k]: { ...h[k], ...patch } })); setExample(false); setPicked(null); };
  const go = (s: Step) => {
    setStep(s);
    requestAnimationFrame(() => { const el = top.current; if (el && el.getBoundingClientRect().top < 0) el.scrollIntoView({ block: "start" }); });
  };

  const active = HABITS.filter((k) => habits[k].on && habits[k].perWeek > 0);
  const shownHabit = focus && active.includes(focus) ? focus : active[0];
  const canProject = age < 60;
  const sixty = view === "sixty" && canProject;
  const until = sixty ? 60 : age;

  const totals = useMemo(() => Object.fromEntries(HABITS.map((k) => {
    const h = habits[k], start = Math.min(h.start, age);
    return [k, h.on ? h.perWeek * WEEKS_PER_YEAR * Math.max(0, until - start) : 0];
  })) as Record<HabitKind, number>, [habits, age, until]);
  const nowTotals = useMemo(() => Object.fromEntries(HABITS.map((k) => {
    const h = habits[k], start = Math.min(h.start, age);
    return [k, h.on ? h.perWeek * WEEKS_PER_YEAR * Math.max(0, age - start) : 0];
  })) as Record<HabitKind, number>, [habits, age]);
  const spent = HABITS.reduce((s, k) => s + (totals[k] / HABIT_SPEC[k].perPrice) * habits[k].price, 0);
  const hours = HABITS.reduce((s, k) => { const m = HABIT_SPEC[k].minutes; return s + (m ? (totals[k] * m) / 60 : 0); }, 0);
  const earliest = active.length ? Math.min(...active.map((k) => Math.min(habits[k].start, age))) : age;

  const cigsWeek = habits.cigs.on ? habits.cigs.perWeek : 0;
  const drinksWeek = habits.drinks.on ? habits.drinks.perWeek : 0;
  const mine: [SmokeBand, DrinkBand] = [smokeBand(cigsWeek), drinkBand(drinksWeek)];
  const shown = picked ?? mine;
  const [or, lo, hi] = HABIT_ODDS[shown[0]][shown[1]];
  const isMine = shown[0] === mine[0] && shown[1] === mine[1];
  const stackM = totals.drinks * CAN_HEIGHT_M;
  const landmark = [...LANDMARKS].reverse().find((l) => stackM >= l.meters);
  const km = (totals.cigs * CIGARETTE_LENGTH_M) / 1000;

  return (
    <div ref={top} className="max-w-3xl w-full flex flex-col gap-6 scroll-mt-24">
      {/* Where you are in the four steps */}
      <nav aria-label={t("stepsLabel")} className="flex flex-wrap items-center gap-x-1 gap-y-2 text-sm">
        {STEPS.map((s, i) => {
          const reachable = i === 0 || active.length > 0;
          return (
            <span key={s} className="flex items-center gap-1">
              {i > 0 && <span aria-hidden className="text-ink-soft/50 px-1">/</span>}
              <button type="button" disabled={!reachable} onClick={() => go(s)} aria-current={s === step ? "step" : undefined}
                className={`rounded-md px-1.5 py-1 transition-colors ${s === step ? "text-ink font-semibold" : "text-ink-soft hover:text-ink disabled:hover:text-ink-soft"}`}>
                <span className="font-mono text-xs mr-1.5 tabular-nums">{i + 1}</span>{t(`step.${s}`)}
              </button>
            </span>
          );
        })}
      </nav>

      <AnimatePresence mode="wait" initial={false}>
        <motion.section key={step} initial={{ opacity: 0, y: 8 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0, y: -4 }}
          transition={{ duration: 0.28, ease: EASE }}
          className="rounded-2xl border border-ink/[0.08] bg-warm p-6 sm:p-8 flex flex-col gap-6">

          {step === "tab" && <>
            <div className="flex flex-col gap-1">
              <h2 className="font-serif text-3xl text-ink">{t("pickTitle")}</h2>
              <p className="text-sm text-ink-soft">{t("pickHint")}</p>
            </div>
            <div className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-4">
              <label htmlFor="hc-age" className="text-ink">{t("age")}</label>
              <NumberBox id="hc-age" min={16} max={90} value={age}
                onCommit={(v) => { setAge(v); setExample(false); }}
                className="h-10 w-20 rounded-lg border border-ink/[0.12] bg-warm px-3 font-mono text-ink tabular-nums focus:border-brand focus:outline-none" />
            </div>
            <div className="flex flex-wrap gap-2" role="group" aria-label={t("pickTitle")}>
              {HABITS.map((k) => (
                <button key={k} type="button" aria-pressed={habits[k].on} onClick={() => set(k, { on: !habits[k].on })}
                  className={`h-11 inline-flex items-center gap-2 rounded-[10px] border px-3.5 text-sm transition-colors ${habits[k].on ? "border-brand bg-brand-soft text-brand" : "border-ink/[0.12] text-ink-soft hover:text-ink"}`}>
                  <Icon kind={k} scale={k === "cigs" ? 0.6 : 0.75} />{t(`habit.${k}.short`)}
                </button>
              ))}
            </div>
            {HABITS.filter((k) => habits[k].on).length > 0 && (
              <div className="flex flex-col divide-y divide-ink/[0.08] border-y border-ink/[0.08]">
                {HABITS.filter((k) => habits[k].on).map((k) => {
                  const h = habits[k], spec = HABIT_SPEC[k], start = Math.min(h.start, age);
                  return (
                    <div key={k} className="flex flex-col gap-2 py-4">
                      <div className="flex items-center justify-between gap-3">
                        <label htmlFor={`hc-${k}`} className="flex items-center gap-2.5 text-ink"><Icon kind={k} scale={k === "cigs" ? 0.7 : 0.85} />{t(`habit.${k}.label`)}</label>
                        <span className="font-mono text-sm text-ink tabular-nums">{fmt.whole(h.perWeek)}</span>
                      </div>
                      <input id={`hc-${k}`} type="range" min={0} max={spec.max} step={spec.step} value={h.perWeek}
                        onChange={(e) => set(k, { perWeek: Number(e.target.value) })} className="w-full accent-[var(--color-brand)] h-6" />
                      <div className="flex flex-wrap items-center justify-between gap-x-4 gap-y-2">
                        <p className="text-xs text-ink-soft">{t(`habit.${k}.hint`)}</p>
                        <label className="flex items-center gap-2 text-sm text-ink-soft">
                          {t("startedAt")}
                          <NumberBox id={`hc-${k}-start`} min={10} max={age} value={start}
                            onCommit={(v) => set(k, { start: v })}
                            className="h-9 w-16 rounded-lg border border-ink/[0.12] bg-warm px-2 font-mono text-ink tabular-nums focus:border-brand focus:outline-none" />
                        </label>
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
            <details>
              <summary className="cursor-pointer text-sm text-ink-soft hover:text-ink">{t("prices")}</summary>
              <div className="mt-3 grid gap-3 sm:grid-cols-2">
                {HABITS.filter((k) => habits[k].on).map((k) => (
                  <label key={k} className="grid grid-cols-[minmax(0,1fr)_6rem] items-center gap-3 text-sm text-ink-soft">
                    <span>{t(`habit.${k}.price`)}</span>
                    <span className="flex items-center gap-1 rounded-lg border border-ink/[0.12] bg-warm px-2 h-9">
                      <span>$</span>
                      <NumberBox id={`hc-${k}-price`} min={0} max={1000} decimals value={habits[k].price}
                        onCommit={(v) => set(k, { price: v })}
                        className="w-full bg-transparent font-mono text-ink tabular-nums focus:outline-none" />
                    </span>
                  </label>
                ))}
              </div>
            </details>
            <div className="flex flex-wrap items-center gap-x-4 gap-y-3">
              <button type="button" className={btnInk} disabled={active.length === 0} onClick={() => go("pile")}>{t("next.tab")}</button>
              {active.length === 0 && <p className="text-sm text-ink-soft">{t("needOne")}</p>}
              {example && (
                <p className="text-sm text-ink-soft">
                  {t("example")}{" "}
                  <button type="button" className="text-brand underline underline-offset-2"
                    onClick={() => { setHabits((h) => Object.fromEntries(HABITS.map((k) => [k, { ...h[k], on: false }])) as typeof h); setExample(false); }}>
                    {t("startZero")}
                  </button>
                </p>
              )}
            </div>
            <p className="text-xs text-ink-soft">{t("private")}</p>
          </>}

          {step === "pile" && shownHabit && <>
            <div className="flex flex-wrap items-center justify-between gap-4">
              <h2 className="font-serif text-3xl text-ink">{sixty ? t("pileSixty") : t("pileNow")}</h2>
              {canProject && (
                <div role="group" aria-label={t("viewLabel")} className="inline-flex rounded-[10px] border border-ink/[0.10] bg-warm-dim/60 p-1 text-sm">
                  {(["now", "sixty"] as const).map((v) => (
                    <button key={v} type="button" aria-pressed={view === v} onClick={() => setView(v)}
                      className={`h-8 rounded-[7px] px-3 transition-colors ${view === v ? "bg-warm text-ink shadow-[0_1px_2px_rgba(0,0,0,0.06)]" : "text-ink-soft hover:text-ink"}`}>
                      {v === "now" ? t("viewNow") : t("viewSixty")}
                    </button>
                  ))}
                </div>
              )}
            </div>
            {active.length > 1 && (
              <div role="tablist" aria-label={t("pileSwitch")} className="flex flex-wrap gap-2">
                {active.map((k) => (
                  <button key={k} type="button" role="tab" aria-selected={k === shownHabit} onClick={() => setFocus(k)}
                    className={`h-9 inline-flex items-center gap-2 rounded-lg border px-3 text-sm transition-colors ${k === shownHabit ? "border-brand bg-brand-soft text-brand" : "border-ink/[0.10] text-ink-soft hover:text-ink"}`}>
                    <Icon kind={k} scale={k === "cigs" ? 0.5 : 0.6} />{t(`habit.${k}.short`)}
                  </button>
                ))}
              </div>
            )}
            {(() => {
              // By 60 keeps the So far unit when the bigger pile still fits (up to 5x as many objects), so switching
              // views grows the same pile instead of redrawing it coarser.
              const k = shownHabit;
              const nowUnit = pileUnit(k, nowTotals[k]);
              const unit = sixty && totals[k] / nowUnit > MAX_MARKS[k] * 5 ? pileUnit(k, totals[k] / 5) : nowUnit;
              const cap = sixty ? MAX_MARKS[k] * 5 + 30 : MAX_MARKS[k] + 30;
              const split = sixty ? Math.ceil(nowTotals[k] / unit - 1e-9) : undefined;
              return (
                <div key={`${k}-${view}`} className="flex flex-col gap-4">
                  <p className="font-serif text-3xl sm:text-4xl text-ink leading-tight">
                    {t.rich(`count.${k}`, { n: () => <Tween value={totals[k]} format={fmt.whole} /> })}
                  </p>
                  <Pile kind={k} total={totals[k]} unit={unit} split={split} cap={cap} />
                  <div className="flex flex-wrap gap-x-6 gap-y-1 text-sm text-ink-soft">
                    <span>{t(`unit.${k}`, { unit })}</span>
                    {sixty && totals[k] > nowTotals[k] && <span className="text-ink">{t(`toCome.${k}`, { n: fmt.whole(totals[k] - nowTotals[k]) })}</span>}
                    {k === "drinks" && totals.drinks > 0 && <>
                      <span>{t("stacked", { m: fmt.whole(stackM), ft: fmt.whole(stackM * 3.281) })}</span>
                      {landmark && <span className="text-ink">{t(`landmark.${landmark.key}`, { x: fmt.one(stackM / landmark.meters) })}</span>}
                      <span>{t("pureAlcohol", { l: fmt.whole(totals.drinks * ALCOHOL_PER_DRINK_L) })}</span>
                    </>}
                    {k === "cigs" && totals.cigs > 0 && <>
                      <span>{t("endToEnd", { km: fmt.one(km), mi: fmt.one(km * 0.6214) })}</span>
                      <span>{t("laps", { n: fmt.whole((km * 1000) / 400) })}</span>
                    </>}
                  </div>
                </div>
              );
            })()}
            <dl className="grid grid-cols-2 gap-6 border-t border-ink/[0.08] pt-6 sm:grid-cols-3">
              <div className="flex flex-col gap-1">
                <dt className="text-sm text-ink-soft">{t("spent")}</dt>
                <dd className="font-serif text-3xl text-ink tabular-nums"><Tween value={spent} format={fmt.money} /></dd>
                <dd className="text-xs text-ink-soft">{t("spentNote")}</dd>
              </div>
              {hours > 0 && (
                <div className="flex flex-col gap-1">
                  <dt className="text-sm text-ink-soft">{t("hours")}</dt>
                  <dd className="font-serif text-3xl text-ink tabular-nums"><Tween value={hours} format={fmt.whole} /></dd>
                  <dd className="text-xs text-ink-soft">{t("hoursNote", { days: fmt.one(hours / 24) })}</dd>
                </div>
              )}
              <div className="flex flex-col gap-1">
                <dt className="text-sm text-ink-soft">{sixty ? t("byAge", { age: 60 }) : t("atAge")}</dt>
                <dd className="font-serif text-3xl text-ink tabular-nums">{fmt.whole(until - earliest)}</dd>
                <dd className="text-xs text-ink-soft">{sixty ? t("sixtyNote") : canProject ? t("nowNote") : t("pastSixty")}</dd>
              </div>
            </dl>
            <div className="flex flex-wrap gap-3">
              <button type="button" className={btnInk} onClick={() => go("mouth")}>{t("next.pile")}</button>
              <button type="button" className={btnQuiet} onClick={() => go("tab")}>{t("edit")}</button>
            </div>
          </>}

          {step === "mouth" && <>
            <h2 className="font-serif text-3xl text-ink">{t("mouthTitle")}</h2>
            <div className="flex flex-col divide-y divide-ink/[0.08] border-y border-ink/[0.08]">
              {active.map((k) => (
                <div key={k} className="grid grid-cols-[2.25rem_minmax(0,1fr)] gap-4 py-4">
                  <div className="pt-1 flex justify-center"><Icon kind={k} scale={k === "cigs" ? 0.8 : 1} /></div>
                  <div className="flex flex-col gap-2">
                    <p className="text-ink leading-relaxed"><span className="font-semibold">{t(`mouth.${k}.title`)}.</span> {t(`mouth.${k}.short`)}</p>
                    {k === "cigs" && habits.cigs.perWeek / 7 > HEAVY_SMOKING_PER_DAY && (
                      <p className="text-ink leading-relaxed">{t("mouth.cigs.heavy")}</p>
                    )}
                    <details className="group">
                      <summary className="cursor-pointer text-sm text-ink-soft hover:text-ink">{t("more")}</summary>
                      <p className="mt-2 text-ink-soft leading-relaxed max-w-prose">{t(`mouth.${k}.body`)}</p>
                      <p className="mt-2 text-xs text-ink-soft">
                        {MOUTH_SOURCES[k].map((s, j) => (
                          <span key={s.url}>{j > 0 && "; "}<a href={s.url} target="_blank" rel="noopener noreferrer" className="underline underline-offset-2 hover:text-brand">{s.name}</a></span>
                        ))}
                      </p>
                    </details>
                  </div>
                </div>
              ))}
            </div>
            <div className="flex flex-wrap gap-3">
              <button type="button" className={btnInk} onClick={() => go("research")}>{t("next.mouth")}</button>
              <button type="button" className={btnQuiet} onClick={() => go("pile")}>{t("back")}</button>
            </div>
          </>}

          {step === "research" && <>
            <h2 className="font-serif text-3xl text-ink leading-tight">{t("researchTitle")}</h2>
            <motion.p key={shown.join("-")} initial={{ opacity: 0, y: 4 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.25, ease: EASE }}
              className="text-lg text-ink leading-relaxed max-w-prose">
              {shown[0] === "never" && shown[1] === "never"
                ? t("verdictBaseline", { who: isMine ? t("whoYou") : t("whoTapped") })
                : t.rich("verdict", {
                    who: isMine ? t("whoYou") : t("whoTapped"),
                    group: t(`group.${shown[0]}.${shown[1]}`),
                    or: () => <span className="font-serif text-3xl text-accent">{fmt.one(or)}×</span>,
                  })}
              {lo && hi && <span className="block text-sm text-ink-soft font-mono mt-1">{t("range", { lo: fmt.one(lo), hi: fmt.one(hi) })}</span>}
            </motion.p>
            {!habits.cigs.on && !habits.drinks.on && <p className="text-sm text-ink-soft max-w-prose">{t("noGridHabits")}</p>}
            <div className="overflow-x-auto">
              <table className="w-full border-separate border-spacing-1.5 tabular-nums">
                <thead>
                  <tr>
                    <th className="sr-only">{t("tableCorner")}</th>
                    {DRINK_BANDS.map((d) => <th key={d} className="pb-1 text-xs font-normal text-ink-soft">{t(`drinkBand.${d}`)}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {SMOKE_BANDS.map((s) => (
                    <tr key={s}>
                      <th scope="row" className="pr-2 text-right text-xs font-normal text-ink-soft whitespace-nowrap">{t(`smokeBand.${s}`)}</th>
                      {DRINK_BANDS.map((d) => {
                        const v = HABIT_ODDS[s][d][0];
                        const k = Math.min(1, Math.log(v) / Math.log(14.23));
                        const on = shown[0] === s && shown[1] === d;
                        return (
                          <td key={d} className="p-0">
                            <button type="button" onClick={() => setPicked([s, d])} aria-pressed={on}
                              aria-label={t("cellLabel", { s: t(`smokeBand.${s}`), d: t(`drinkBand.${d}`), v: fmt.one(v) })}
                              className={`w-full h-14 rounded-[10px] font-serif text-2xl text-ink transition-[box-shadow,transform] active:scale-[0.98] ${on ? "shadow-[inset_0_0_0_2px_var(--color-ink)]" : ""}`}
                              style={{ background: `color-mix(in srgb, var(--color-accent) ${Math.round(k * 78)}%, var(--color-warm-dim))` }}>
                              {fmt.one(v)}
                            </button>
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <p className="text-sm text-ink-soft max-w-prose">{t("multiply")}</p>
            <details>
              <summary className="cursor-pointer text-sm text-ink-soft hover:text-ink">{t("caveatTitle")}</summary>
              <p className="mt-2 text-sm text-ink-soft max-w-prose leading-relaxed">{t("caveat")}</p>
              <p className="mt-2 text-xs leading-relaxed text-ink-soft max-w-prose">
                {t("sourceNote", { cases: fmt.whole(HABIT_ODDS_SOURCE.cases), controls: fmt.whole(HABIT_ODDS_SOURCE.controls) })}{" "}
                <a href={HABIT_ODDS_SOURCE.url} target="_blank" rel="noopener noreferrer" className="text-brand underline underline-offset-2">{t("readPaper")}</a>
              </p>
            </details>
            <div className="flex flex-wrap gap-3">
              <Link href="/screener" className="h-11 inline-flex items-center rounded-[10px] bg-accent px-5 font-semibold text-white transition-colors hover:bg-accent-dark">{t("ctaScreener")}</Link>
              <Link href="/interactive" className={btnQuiet}>{t("ctaMore")}</Link>
              <button type="button" className="h-11 px-2 text-sm text-ink-soft hover:text-ink transition-colors" onClick={() => go("tab")}>{t("startOver")}</button>
            </div>
          </>}
        </motion.section>
      </AnimatePresence>
    </div>
  );
}
