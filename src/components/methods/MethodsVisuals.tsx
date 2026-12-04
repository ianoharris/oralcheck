"use client";

import { useState } from "react";
import { motion, useReducedMotion } from "framer-motion";

/**
 * The pictures on /methods (Ian, 4 Dec 2026: "make the methods more visual so it makes sense").
 * Every number arrives as a prop from the server page, which reads it from the screener's own weights
 * (QUESTION_SKELETON) and tier bounds, so a picture cannot drift from what the screener scores.
 */

const EASE = [0.22, 1, 0.36, 1] as const;
const VIEW = { once: true, margin: "-60px" } as const;

export type Band = { key: string; label: string; from: number; to: number; tint: string; strong: string };

function bandOf(bands: Band[], score: number) {
  return bands.find((b) => score >= b.from && score <= b.to) ?? bands[bands.length - 1];
}

/* ---------- 1. Answers to points to band ---------- */

export type Profile = { tab: string; who: string; rows: { label: string; points: number; bonus?: boolean }[] };

export function ScoreWalkthrough({ profiles, bands, max, text }: {
  profiles: Profile[]; bands: Band[]; max: number;
  text: { answers: string; points: string; total: string; band: string; zeroNote: string; symptomNote: string; pick: string };
}) {
  const [k, setK] = useState(0);
  const reduce = useReducedMotion();
  const p = profiles[k];
  const total = p.rows.reduce((s, r) => s + r.points, 0);
  const band = bandOf(bands, total);
  return (
    <div className="rounded-2xl border border-warm-dim bg-warm p-5 sm:p-7 flex flex-col gap-6">
      <div className="flex flex-wrap gap-2" role="tablist" aria-label={text.pick}>
        {profiles.map((pr, i) => (
          <button key={pr.tab} type="button" role="tab" aria-selected={i === k} onClick={() => setK(i)}
            className={`min-h-10 rounded-full px-4 text-sm font-semibold transition-colors ${i === k ? "bg-brand text-white" : "border border-ink/[0.12] text-ink hover:bg-warm-dim/60"}`}>
            {pr.tab}
          </button>
        ))}
      </div>
      <p className="font-serif text-xl sm:text-2xl leading-snug text-ink">{p.who}</p>

      <div className="flex flex-col gap-2" key={k}>
        <div className="grid grid-cols-[minmax(0,1fr)_auto] gap-4 text-xs uppercase tracking-wider text-ink-soft">
          <span>{text.answers}</span><span>{text.points}</span>
        </div>
        {p.rows.map((r, i) => (
          <motion.div key={r.label} initial={reduce ? false : { opacity: 0, x: -8 }} whileInView={{ opacity: 1, x: 0 }} viewport={VIEW}
            transition={{ delay: i * 0.12, duration: 0.35, ease: EASE }}
            className="grid grid-cols-[minmax(0,1fr)_auto] items-center gap-4 border-t border-ink/[0.06] pt-2">
            <span className={`text-sm leading-snug ${r.bonus ? "text-accent-dark font-semibold" : "text-ink"}`}>{r.label}</span>
            <span className="flex items-center gap-1" aria-label={`${r.points}`}>
              {Array.from({ length: r.points }, (_, j) => (
                <span key={j} className={`h-3 w-3 rounded-[3px] ${r.bonus ? "bg-accent" : "bg-brand"}`} />
              ))}
              <span className="ml-2 w-6 text-right font-mono text-sm tabular-nums text-ink">+{r.points}</span>
            </span>
          </motion.div>
        ))}
        <p className="text-xs text-ink-soft pt-1">{text.zeroNote}</p>
      </div>

      {/* The total, stacked on the 0 to max scale, and the band it lands in */}
      <div className="flex flex-col gap-2">
        <div className="flex items-baseline justify-between gap-4">
          <span className="text-sm text-ink-soft">{text.total}</span>
          <span className="font-serif text-4xl text-ink tabular-nums">{total}<span className="text-base text-ink-soft"> / {max}</span></span>
        </div>
        <div className="relative h-4 rounded-full overflow-hidden flex" aria-hidden>
          {bands.map((b) => (
            <div key={b.key} style={{ width: `${((b.to - b.from + 1) / (max + 1)) * 100}%`, backgroundColor: `color-mix(in srgb, var(${b.tint}) 22%, transparent)` }} />
          ))}
          <div className="absolute inset-0 flex">
            {p.rows.map((r, i) => {
              return (
                <motion.div key={`${k}-${r.label}`} initial={reduce ? false : { scaleX: 0 }} whileInView={{ scaleX: 1 }} viewport={VIEW}
                  transition={{ delay: 0.3 + i * 0.12, duration: 0.35, ease: EASE }}
                  style={{ width: `${(r.points / (max + 1)) * 100}%`, transformOrigin: "left" }}
                  className={`h-full border-r border-warm ${r.bonus ? "bg-accent" : "bg-brand"}`} />
              );
            })}
          </div>
        </div>
        <div className="flex text-[11px] font-mono text-ink-soft tabular-nums" aria-hidden>
          {bands.map((b) => (
            <span key={b.key} style={{ width: `${((b.to - b.from + 1) / (max + 1)) * 100}%` }} className="truncate">{b.from}</span>
          ))}
        </div>
        <motion.p key={`band-${k}`} initial={reduce ? false : { opacity: 0 }} whileInView={{ opacity: 1 }} viewport={VIEW} transition={{ delay: 0.3 + p.rows.length * 0.12, duration: 0.3 }}
          className="text-ink">
          {text.band}{" "}
          <span className="rounded-full px-3 py-1 text-sm font-semibold" style={{ color: `var(${band.strong})`, backgroundColor: `color-mix(in srgb, var(${band.tint}) 18%, transparent)` }}>{band.label}</span>
        </motion.p>
      </div>
      <p className="text-sm text-ink-soft border-t border-ink/[0.06] pt-4">{text.symptomNote}</p>
    </div>
  );
}

/* ---------- 2. What counts most: the heaviest answer to each question ---------- */

export type WeightBar = { id: string; label: string; answer: string; points: number; or: string; override?: boolean };

export function WeightBars({ bars, overrideNote }: { bars: WeightBar[]; overrideNote: string }) {
  const reduce = useReducedMotion();
  const top = Math.max(...bars.map((b) => b.points));
  return (
    <ul className="flex flex-col gap-3">
      {bars.map((b, i) => (
        <li key={b.id} className="grid grid-cols-[minmax(0,9rem)_minmax(0,1fr)] sm:grid-cols-[13rem_minmax(0,1fr)] items-center gap-3 sm:gap-4">
          <span className="text-sm leading-tight text-ink">
            {b.label}
            <span className="block text-xs text-ink-soft">{b.answer}</span>
            <span className={`block text-xs ${b.override ? "text-accent-dark" : "text-ink-soft/80"}`}>{b.override ? overrideNote : b.or}</span>
          </span>
          <span className="flex items-center gap-3 min-w-0">
            <span className="relative h-5 flex-1">
              <motion.span initial={reduce ? false : { scaleX: 0 }} whileInView={{ scaleX: 1 }} viewport={VIEW}
                transition={{ delay: i * 0.05, duration: 0.5, ease: EASE }}
                style={{ width: `${(b.points / top) * 100}%`, transformOrigin: "left" }}
                className={`absolute inset-y-0 left-0 rounded-r-md ${b.override ? "bg-accent" : "bg-brand"}`} />
            </span>
            <span className="w-5 shrink-0 text-right font-mono text-sm tabular-nums text-ink">{b.points}</span>
          </span>
        </li>
      ))}
    </ul>
  );
}

/* ---------- 3. From odds ratio to points: the formula as a curve ---------- */

export type CurveDot = { label: string; or: number; points: number; formula?: number };

export function PointsCurve({ dots, k, text }: {
  dots: CurveDot[]; k: number;
  text: { xAxis: string; yAxis: string; tapHint: string; judged: string; anchor: string; reads: string };
}) {
  const reduce = useReducedMotion();
  const W = 460, H = 320, L = 40, R = 12, T = 20, B = 48;
  const xMax = 12, yMax = 12;
  const x = (or: number) => L + (Math.log(or) / Math.log(xMax)) * (W - L - R);
  const y = (p: number) => H - B - (p / yMax) * (H - T - B);
  const curve = Array.from({ length: 60 }, (_, i) => 1 + (i / 59) * (xMax - 1))
    .map((o, i) => `${i ? "L" : "M"}${x(o).toFixed(1)},${y(Math.log(o) * k).toFixed(1)}`).join(" ");
  // Answers that share a spot are drawn once and read together.
  const groups = new Map<string, CurveDot[]>();
  for (const d of dots) { const key = `${d.or}:${d.points}:${d.formula ?? ""}`; groups.set(key, [...(groups.get(key) ?? []), d]); }
  const list = [...groups.values()];
  const anchorIdx = list.findIndex((g) => g[0].or === 6);
  const [sel, setSel] = useState(anchorIdx >= 0 ? anchorIdx : 0);
  const s = list[sel];
  return (
    <figure className="flex flex-col gap-3">
      <svg viewBox={`0 0 ${W} ${H}`} className="w-full h-auto" role="img" aria-label={`${text.yAxis} / ${text.xAxis}`}>
        {[1, 2, 3, 4, 6, 10].map((o) => (
          <g key={o}>
            <line x1={x(o)} x2={x(o)} y1={T} y2={H - B} className="stroke-ink/[0.07]" />
            <text x={x(o)} y={H - B + 20} textAnchor="middle" className="fill-ink-soft text-[15px] font-mono">{o}×</text>
          </g>
        ))}
        {[0, 2, 4, 6, 8, 10].map((p) => (
          <g key={p}>
            <line x1={L} x2={W - R} y1={y(p)} y2={y(p)} className="stroke-ink/[0.07]" />
            <text x={L - 10} y={y(p) + 4} textAnchor="end" className="fill-ink-soft text-[15px] font-mono">{p}</text>
          </g>
        ))}
        <text x={(W + L) / 2} y={H - 6} textAnchor="middle" className="fill-ink-soft text-[15px]">{text.xAxis}</text>
        <text x={12} y={T + 4} className="fill-ink-soft text-[15px]">{text.yAxis}</text>
        <motion.path d={curve} fill="none" strokeWidth={2.5} className="stroke-brand/50"
          initial={reduce ? false : { pathLength: 0 }} whileInView={{ pathLength: 1 }} viewport={VIEW} transition={{ duration: 1.2, ease: EASE }} />
        {list.map((g, i) => {
          const d = g[0];
          const on = i === sel;
          return (
            <g key={i} onClick={() => setSel(i)} onMouseEnter={() => setSel(i)} className="cursor-pointer" tabIndex={0}
              onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") setSel(i); }} role="button" aria-label={g.map((x2) => x2.label).join(", ")}>
              {d.formula !== undefined && (
                <>
                  <line x1={x(d.or)} x2={x(d.or)} y1={y(d.formula)} y2={y(d.points)} strokeDasharray="3 3" className="stroke-accent" strokeWidth={1.5} />
                  <circle cx={x(d.or)} cy={y(d.formula)} r={5} fill="none" strokeWidth={1.5} className="stroke-accent" />
                </>
              )}
              <circle cx={x(d.or)} cy={y(d.points)} r={on ? 8.5 : 6.5} className={d.formula !== undefined ? "fill-accent" : "fill-brand"}
                stroke="var(--color-warm, #fff)" strokeWidth={2} />
              <circle cx={x(d.or)} cy={y(d.points)} r={14} fill="transparent" />
            </g>
          );
        })}
      </svg>
      <figcaption className="min-h-12 rounded-xl bg-warm-dim/60 px-4 py-3 text-sm text-ink" aria-live="polite">
        <span className="font-semibold">{s.map((d) => d.label).join(" · ")}</span>
        <span className="text-ink-soft"> {text.reads.replace("{or}", String(s[0].or)).replace("{points}", String(s[0].points))}</span>
        {s[0].formula !== undefined && <span className="block text-accent-dark">{text.judged.replace("{n}", String(s[0].formula))}</span>}
        {s[0].or === 6 && <span className="block text-ink-soft">{text.anchor}</span>}
      </figcaption>
      <p className="text-xs text-ink-soft">{text.tapHint}</p>
    </figure>
  );
}

/* ---------- 4. Smoking and drinking together ---------- */

export function CombinedPoints({ tobacco, alcohol, bonus, text }: {
  tobacco: number; alcohol: number; bonus: number;
  text: { smoke: string; drink: string; multiplied: string; measured: string; bonus: string };
}) {
  const reduce = useReducedMotion();
  const cols = [
    { label: text.smoke, parts: [{ n: tobacco, c: "bg-brand" }] },
    { label: text.drink, parts: [{ n: alcohol, c: "bg-brand/60" }] },
    { label: text.multiplied, parts: [{ n: tobacco, c: "bg-brand" }, { n: alcohol, c: "bg-brand/60" }] },
    { label: text.measured, parts: [{ n: tobacco, c: "bg-brand" }, { n: alcohol, c: "bg-brand/60" }, { n: bonus, c: "bg-accent" }] },
  ];
  const top = tobacco + alcohol + bonus;
  return (
    <div className="grid grid-cols-4 gap-3 sm:gap-6 items-end">
      {cols.map((col, i) => {
        const sum = col.parts.reduce((s, p) => s + p.n, 0);
        return (
          <div key={col.label} className="flex flex-col items-center gap-2">
            <span className="font-serif text-2xl text-ink tabular-nums">{sum}</span>
            <motion.div initial={reduce ? false : { scaleY: 0 }} whileInView={{ scaleY: 1 }} viewport={VIEW}
              transition={{ delay: i * 0.25, duration: 0.5, ease: EASE }} style={{ transformOrigin: "bottom", height: `${(sum / top) * 11}rem` }}
              className="w-full max-w-20 flex flex-col-reverse rounded-t-lg overflow-hidden">
              {col.parts.map((p, j) => <div key={j} className={`${p.c} border-t border-warm`} style={{ height: `${(p.n / sum) * 100}%` }} />)}
            </motion.div>
            <span className="text-center text-xs sm:text-sm leading-tight text-ink-soft min-h-10">{col.label}</span>
          </div>
        );
      })}
      <p className="col-span-4 text-sm text-accent-dark"><span className="inline-block h-3 w-3 rounded-[3px] bg-accent align-middle mr-2" />{text.bonus}</p>
    </div>
  );
}

/* ---------- 5. The four bands, with the reference profiles on them ---------- */

export function BandScale({ bands, max, marks, overrideNote }: {
  bands: Band[]; max: number; marks: { score: number; label: string }[]; overrideNote: string;
}) {
  const reduce = useReducedMotion();
  const pos = (s: number) => `${((s + 0.5) / (max + 1)) * 100}%`;
  return (
    <div className="flex flex-col gap-5">
      <div className="relative pt-9">
        {marks.map((m, i) => (
          <motion.span key={m.score} initial={reduce ? false : { opacity: 0, y: -6 }} whileInView={{ opacity: 1, y: 0 }} viewport={VIEW}
            transition={{ delay: 0.4 + i * 0.12, duration: 0.3, ease: EASE }}
            className="absolute top-0 -translate-x-1/2 flex flex-col items-center" style={{ left: pos(m.score) }}>
            <span className="grid h-6 min-w-6 place-items-center rounded-full bg-ink px-1 font-mono text-[11px] text-warm tabular-nums">{m.score}</span>
            <span className="h-3 w-px bg-ink/50" />
          </motion.span>
        ))}
        <div className="flex h-10 overflow-hidden rounded-xl">
          {bands.map((b, i) => (
            <motion.div key={b.key} initial={reduce ? false : { opacity: 0 }} whileInView={{ opacity: 1 }} viewport={VIEW} transition={{ delay: i * 0.1, duration: 0.4 }}
              style={{ width: `${((b.to - b.from + 1) / (max + 1)) * 100}%`, backgroundColor: `color-mix(in srgb, var(${b.tint}) 30%, transparent)`, color: `var(${b.strong})` }}
              className="flex items-center justify-center px-1 text-[11px] sm:text-xs font-semibold whitespace-nowrap overflow-hidden">
              {b.to - b.from >= 8 ? b.label : ""}
            </motion.div>
          ))}
        </div>
        <div className="mt-1 flex font-mono text-[11px] text-ink-soft tabular-nums">
          {bands.map((b) => (
            <span key={b.key} style={{ width: `${((b.to - b.from + 1) / (max + 1)) * 100}%` }}>{b.from}</span>
          ))}
          <span className="-ml-4">{max}</span>
        </div>
      </div>
      <ul className="grid gap-2 sm:grid-cols-2">
        {bands.map((b) => (
          <li key={b.key} className="flex items-center gap-2 text-sm">
            <span className="h-3 w-3 rounded-[3px]" style={{ backgroundColor: `var(${b.tint})` }} />
            <span className="font-semibold" style={{ color: `var(${b.strong})` }}>{b.label}</span>
            <span className="font-mono text-ink-soft tabular-nums">{b.from}{b.to >= max ? "+" : `–${b.to}`}</span>
          </li>
        ))}
      </ul>
      <ol className="flex flex-col gap-1.5 border-t border-warm-dim pt-4">
        {marks.map((m) => (
          <li key={m.score} className="grid grid-cols-[2.5rem_minmax(0,1fr)_auto] items-baseline gap-3 text-sm">
            <span className="font-mono text-ink tabular-nums">{m.score}</span>
            <span className="text-ink-soft">{m.label}</span>
            <span className="text-xs font-semibold" style={{ color: `var(${bandOf(bands, m.score).strong})` }}>{bandOf(bands, m.score).label}</span>
          </li>
        ))}
      </ol>
      <p className="rounded-xl bg-accent/10 px-4 py-3 text-sm text-ink">{overrideNote}</p>
    </div>
  );
}
