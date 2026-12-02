"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { useTranslations, useLocale } from "next-intl";
import { animate, motion } from "framer-motion";
import { Link } from "@/i18n/navigation";
import {
  ALCOHOL_PER_DRINK_L, CAN_HEIGHT_M, CIGARETTE_LENGTH_M, DRINK_BANDS, HABIT_ODDS, HABIT_ODDS_SOURCE, LANDMARKS,
  SMOKE_BANDS, WEEKS_PER_YEAR, drinkBand, smokeBand, type DrinkBand, type SmokeBand,
} from "@/lib/habitOdds";

const MAX_MARKS = 320;

function useNumber(locale: string) {
  return useMemo(() => {
    const whole = new Intl.NumberFormat(locale, { maximumFractionDigits: 0 });
    const one = new Intl.NumberFormat(locale, { maximumFractionDigits: 1 });
    return { whole: (n: number) => whole.format(Math.round(n)), one: (n: number) => (n >= 10 ? whole.format(Math.round(n)) : one.format(n)) };
  }, [locale]);
}

function Tween({ value, format, className }: { value: number; format: (n: number) => string; className?: string }) {
  const ref = useRef<HTMLSpanElement>(null);
  const from = useRef(0);
  useEffect(() => {
    const c = animate(from.current, value, { duration: 0.6, ease: "easeOut",
      onUpdate: (v) => { if (ref.current) ref.current.textContent = format(v); } });
    from.current = value;
    return () => c.stop();
  }, [value, format]);
  return <span ref={ref} className={className}>{format(value)}</span>;
}

/** A pile of marks, one per unit, chosen so the pile stays readable. */
function pile({ total, units, kind }: { total: number; units: number[]; kind: "can" | "pack" }) {
  const unit = units.find((u) => total / u <= MAX_MARKS) ?? units[units.length - 1];
  const n = Math.min(MAX_MARKS + 40, Math.ceil(total / unit - 1e-9));
  return {
    unit,
    node: (
      <div className="flex flex-wrap gap-[3px] min-h-5" aria-hidden>
        {Array.from({ length: n }, (_, k) => (
          <motion.span key={k} initial={{ opacity: 0, scale: 0.3, y: -6 }} animate={{ opacity: 1, scale: 1, y: 0 }}
            transition={{ delay: Math.min(k * 0.004, 0.6), duration: 0.25, ease: "easeOut" }}
            className={kind === "can"
              ? "block w-[11px] h-[17px] rounded-[3px] bg-brand/70 shadow-[inset_0_3px_0_var(--color-brand)]"
              : "block w-[12px] h-[16px] rounded-[2px] bg-accent shadow-[inset_0_4px_0_var(--color-accent-dark)]"} />
        ))}
      </div>
    ),
  };
}

function Slider({ id, label, value, min, max, step = 1, onChange, hint, display }: {
  id: string; label: string; value: number; min: number; max: number; step?: number;
  onChange: (v: number) => void; hint?: string; display: string;
}) {
  return (
    <div className="flex flex-col gap-1.5">
      <div className="flex items-baseline justify-between gap-3">
        <label htmlFor={id} className="font-semibold text-ink">{label}</label>
        <span className="font-serif text-2xl text-brand tabular-nums">{display}</span>
      </div>
      <input id={id} type="range" min={min} max={max} step={step} value={value}
        onChange={(e) => onChange(Number(e.target.value))} className="w-full accent-[var(--color-brand)] h-7" />
      {hint && <p className="text-xs text-ink-soft">{hint}</p>}
    </div>
  );
}

export default function HabitCounter() {
  const t = useTranslations("Habits");
  const locale = useLocale();
  const fmt = useNumber(locale);
  const [age, setAge] = useState(28);
  const [dw, setDw] = useState(12);
  const [ds, setDs] = useState(19);
  const [cw, setCw] = useState(35);
  const [cs, setCs] = useState(18);
  const [example, setExample] = useState(true);
  const [picked, setPicked] = useState<[SmokeBand, DrinkBand] | null>(null);

  const touch = () => { setExample(false); setPicked(null); };
  const drinkStart = Math.min(ds, age), smokeStart = Math.min(cs, age);
  const drinks = dw * WEEKS_PER_YEAR * Math.max(0, age - drinkStart);
  const cigs = cw * WEEKS_PER_YEAR * Math.max(0, age - smokeStart);
  const mine: [SmokeBand, DrinkBand] = [smokeBand(cw), drinkBand(dw)];
  const shown = picked ?? mine;
  const [or, lo, hi] = HABIT_ODDS[shown[0]][shown[1]];
  const isMine = shown[0] === mine[0] && shown[1] === mine[1];

  const cans = pile({ total: drinks, units: [24, 48, 120, 240, 1200, 2400], kind: "can" });
  const packs = pile({ total: cigs, units: [20, 40, 100, 200, 1000, 2000], kind: "pack" });
  const stackM = drinks * CAN_HEIGHT_M;
  const landmark = [...LANDMARKS].reverse().find((l) => stackM >= l.meters);
  const km = (cigs * CIGARETTE_LENGTH_M) / 1000;

  return (
    <div className="grid gap-6 lg:grid-cols-[minmax(0,22rem)_minmax(0,1fr)] items-start">
      {/* Inputs */}
      <section aria-label={t("inputsLabel")}
        className="rounded-3xl border border-warm-dim bg-warm-dim/60 p-6 flex flex-col gap-5 lg:sticky lg:top-20">
        <h2 className="font-serif text-2xl text-ink">{t("inputsTitle")}</h2>
        <Slider id="hc-age" label={t("age")} value={age} min={16} max={90} display={fmt.whole(age)}
          onChange={(v) => { setAge(v); touch(); }} />
        <div className="h-px bg-warm-dim" />
        <Slider id="hc-dw" label={t("drinksWeek")} value={dw} min={0} max={70} display={fmt.whole(dw)}
          onChange={(v) => { setDw(v); touch(); }} hint={t("drinkHint")} />
        {dw > 0 && (
          <Slider id="hc-ds" label={t("startedDrinking")} value={drinkStart} min={12} max={age}
            display={t("yearsAgo", { age: drinkStart, years: age - drinkStart })} onChange={(v) => { setDs(v); touch(); }} />
        )}
        <div className="h-px bg-warm-dim" />
        <Slider id="hc-cw" label={t("cigsWeek")} value={cw} min={0} max={420} step={5} display={fmt.whole(cw)}
          onChange={(v) => { setCw(v); touch(); }} hint={t("cigHint")} />
        {cw > 0 && (
          <Slider id="hc-cs" label={t("startedSmoking")} value={smokeStart} min={10} max={age}
            display={t("yearsAgo", { age: smokeStart, years: age - smokeStart })} onChange={(v) => { setCs(v); touch(); }} />
        )}
        {example && (
          <p className="text-sm text-ink-soft">
            {t("example")}{" "}
            <button type="button" className="font-semibold text-brand underline underline-offset-2"
              onClick={() => { setDw(0); setCw(0); touch(); }}>{t("startZero")}</button>
          </p>
        )}
        <p className="text-xs text-ink-soft">{t("private")}</p>
      </section>

      <div className="flex flex-col gap-6 min-w-0">
        {/* Drinks */}
        <section className="rounded-3xl border border-warm-dim bg-warm p-6 flex flex-col gap-3" aria-live="polite">
          {drinks < 1 ? <h2 className="font-serif text-3xl text-ink">{t("noDrinks")}</h2> : (
            <>
              <h2 className="font-serif text-3xl sm:text-4xl text-ink leading-tight">
                {t.rich("drinksTotal", { n: () => <Tween value={drinks} format={fmt.whole} className="text-brand" /> })}
              </h2>
              {cans.node}
              <p className="text-sm text-ink-soft">{t("canKey", { unit: cans.unit, cases: fmt.whole(drinks / 24) })}</p>
              <div className="flex flex-wrap gap-x-6 gap-y-1 text-ink-soft">
                <span>{t("stacked", { m: fmt.whole(stackM), ft: fmt.whole(stackM * 3.281) })}</span>
                {landmark && <span className="font-semibold text-ink">{t(`landmark.${landmark.key}`, { x: fmt.one(stackM / landmark.meters) })}</span>}
                <span>{t("pureAlcohol", { l: fmt.whole(drinks * ALCOHOL_PER_DRINK_L) })}</span>
              </div>
            </>
          )}
        </section>

        {/* Cigarettes */}
        <section className="rounded-3xl border border-warm-dim bg-warm p-6 flex flex-col gap-3" aria-live="polite">
          {cigs < 1 ? <h2 className="font-serif text-3xl text-ink">{t("noCigs")}</h2> : (
            <>
              <h2 className="font-serif text-3xl sm:text-4xl text-ink leading-tight">
                {t.rich("cigsTotal", { n: () => <Tween value={cigs} format={fmt.whole} className="text-accent" /> })}
              </h2>
              {packs.node}
              <p className="text-sm text-ink-soft">{t("packKey", { unit: packs.unit, packs: fmt.whole(cigs / 20) })}</p>
              <div className="flex flex-wrap gap-x-6 gap-y-1 text-ink-soft">
                <span>{t("endToEnd", { km: fmt.one(km), mi: fmt.one(km * 0.6214) })}</span>
                <span>{t("laps", { n: fmt.whole((km * 1000) / 400) })}</span>
              </div>
            </>
          )}
        </section>

        {/* The research */}
        <section className="rounded-3xl border border-warm-dim bg-warm p-6 flex flex-col gap-4">
          <h2 className="font-serif text-3xl text-ink leading-tight">{t("researchTitle")}</h2>
          <motion.p key={shown.join("-")} initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }} className="text-lg text-ink leading-relaxed">
            {shown[0] === "never" && shown[1] === "never"
              ? t("verdictBaseline", { who: isMine ? t("whoYou") : t("whoTapped") })
              : t.rich("verdict", {
                  who: isMine ? t("whoYou") : t("whoTapped"),
                  group: t(`group.${shown[0]}.${shown[1]}`),
                  or: () => <span className="font-serif text-3xl text-accent">{fmt.one(or)}×</span>,
                })}
            {lo && hi && <span className="block text-sm text-ink-soft">{t("range", { lo: fmt.one(lo), hi: fmt.one(hi) })}</span>}
          </motion.p>

          <div className="overflow-x-auto">
            <table className="w-full border-separate border-spacing-1.5 tabular-nums">
              <thead>
                <tr>
                  <th className="sr-only">{t("tableCorner")}</th>
                  {DRINK_BANDS.map((d) => <th key={d} className="text-xs font-semibold text-ink-soft pb-1">{t(`drinkBand.${d}`)}</th>)}
                </tr>
              </thead>
              <tbody>
                {SMOKE_BANDS.map((s) => (
                  <tr key={s}>
                    <th scope="row" className="text-xs font-semibold text-ink-soft text-right pr-2 whitespace-nowrap">{t(`smokeBand.${s}`)}</th>
                    {DRINK_BANDS.map((d) => {
                      const v = HABIT_ODDS[s][d][0];
                      const k = Math.min(1, Math.log(v) / Math.log(14.23));
                      const on = shown[0] === s && shown[1] === d;
                      return (
                        <td key={d} className="p-0">
                          <motion.button type="button" onClick={() => setPicked([s, d])} whileHover={{ y: -2 }} whileTap={{ scale: 0.97 }}
                            aria-pressed={on} aria-label={t("cellLabel", { s: t(`smokeBand.${s}`), d: t(`drinkBand.${d}`), v: fmt.one(v) })}
                            className={`w-full rounded-xl py-3 font-serif text-2xl text-ink outline-offset-2 transition-[outline-color] outline-[3px] outline-solid ${on ? "outline-ink" : "outline-transparent"}`}
                            style={{ background: `color-mix(in srgb, var(--color-accent) ${Math.round(k * 80)}%, var(--color-warm-dim))` }}>
                            {fmt.one(v)}
                          </motion.button>
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="text-sm text-ink-soft">{t("multiply")}</p>
          <p className="text-sm text-ink-soft">{t("caveat")}</p>
          <div className="flex flex-wrap items-center gap-3">
            <Link href="/screener" className="rounded-full bg-brand px-5 py-2.5 font-semibold text-white hover:bg-brand-dark transition-colors">{t("ctaScreener")}</Link>
            <Link href="/interactive/mouthful" className="rounded-full border border-brand/40 px-5 py-2.5 font-semibold text-brand hover:bg-brand-soft transition-colors">{t("ctaMouthful")}</Link>
          </div>
        </section>

        <p className="text-xs text-ink-soft leading-relaxed max-w-prose">
          {t("sourceNote", { cases: fmt.whole(HABIT_ODDS_SOURCE.cases), controls: fmt.whole(HABIT_ODDS_SOURCE.controls) })}{" "}
          <a href={HABIT_ODDS_SOURCE.url} target="_blank" rel="noopener noreferrer" className="text-brand underline underline-offset-2">{t("readPaper")}</a>
        </p>
      </div>
    </div>
  );
}
