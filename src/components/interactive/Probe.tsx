"use client";

import { motion } from "framer-motion";

/**
 * A periodontal probe: the thin graduated instrument a hygienist slides along the gum, marked 1 to 10 with dark
 * bands at 4 to 5 and 9 to 10 like a UNC probe. Mouthful's signature: it is the timer, it measures each answer's
 * points, and the final score is a row of probes like a gum chart. Horizontal by default; `vertical` for the chart.
 */
export default function Probe({ value, max = 10, vertical = false, tone = "brand", label, ticks = true, instant = false }: {
  value: number; max?: number; vertical?: boolean; tone?: "brand" | "accent" | "ink"; label?: string; ticks?: boolean; instant?: boolean;
}) {
  const k = Math.max(0, Math.min(1, value / max));
  const fill = tone === "accent" ? "var(--color-accent)" : tone === "ink" ? "var(--color-ink)" : "var(--color-brand)";
  const marks = Array.from({ length: max + 1 }, (_, i) => i);
  if (vertical) {
    return (
      <div className="relative h-full w-3 rounded-full bg-ink/[0.07] overflow-hidden" role="img" aria-label={label}>
        {[4, 9].map((b) => (
          <span key={b} className="absolute inset-x-0 bg-ink/[0.10]" style={{ bottom: `${(b / max) * 100}%`, height: `${100 / max}%` }} />
        ))}
        <motion.span className="absolute inset-x-0 bottom-0 origin-bottom rounded-full" style={{ background: fill, height: "100%" }}
          initial={instant ? false : { scaleY: 0 }} animate={{ scaleY: k }} transition={{ duration: instant ? 0 : 0.6, ease: [0.22, 1, 0.36, 1] }} />
      </div>
    );
  }
  return (
    <div className="flex flex-col gap-1.5" role="img" aria-label={label}>
      <div className="relative h-2.5 rounded-full bg-ink/[0.07] overflow-hidden">
        {[4, 9].map((b) => (
          <span key={b} className="absolute inset-y-0 bg-ink/[0.10]" style={{ left: `${(b / max) * 100}%`, width: `${100 / max}%` }} />
        ))}
        <motion.span className="absolute inset-y-0 left-0 w-full origin-left rounded-full" style={{ background: fill }}
          initial={instant ? false : { scaleX: 0 }} animate={{ scaleX: k }}
          transition={{ duration: instant ? 0 : 0.6, ease: [0.22, 1, 0.36, 1] }} />
      </div>
      {ticks && (
        <div className="relative h-3 font-mono text-[11px] leading-none text-ink-soft tabular-nums" aria-hidden>
          {marks.filter((m) => m > 0).map((m) => (
            <span key={m} className="absolute -translate-x-1/2" style={{ left: `${(m / max) * 100 - 100 / max / 2}%` }}>{m}</span>
          ))}
        </div>
      )}
    </div>
  );
}
