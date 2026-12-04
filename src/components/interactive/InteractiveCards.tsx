"use client";

import { useTranslations } from "next-intl";
import { motion } from "framer-motion";
import { Link } from "@/i18n/navigation";
import Probe from "./Probe";
import { ICON } from "./HabitIcons";
import type { HabitKind } from "@/lib/habitOdds";

const EASE = [0.22, 1, 0.36, 1] as const;
const WORDS: [string, number][] = [["Tongue", 1], ["Gums", 2], ["Tonsils", 4], ["Gingiva", 7], ["Oropharynx", 9]];

export function MouthfulPreview() {
  return (
    <div className="w-full max-w-sm flex flex-col gap-3" aria-hidden>
      {WORDS.map(([w, p]) => (
        <div key={w} className="grid grid-cols-[6.5rem_minmax(0,1fr)_1.5rem] items-center gap-3">
          <span className="text-sm text-ink">{w}</span>
          <Probe value={p} ticks={false} tone={p >= 7 ? "accent" : "brand"} />
          <span className="font-mono text-sm text-ink-soft tabular-nums text-right">{p}</span>
        </div>
      ))}
    </div>
  );
}

const PILE: HabitKind[] = [...Array(14).fill("drinks"), ...Array(9).fill("cigs"), ...Array(4).fill("pouches"), "vapes", "dip"];

export function HabitsPreview() {
  return (
    <div className="flex flex-wrap items-end gap-1.5 max-w-xs" aria-hidden>
      {PILE.map((k, i) => {
        const ic = ICON[k];
        return (
          <motion.span key={i} initial={{ opacity: 0, y: -6 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }}
            transition={{ delay: 0.1 + i * 0.02, duration: 0.3, ease: EASE }}
            className="block bg-no-repeat bg-contain" style={{ width: ic.w, height: ic.h, backgroundImage: ic.bg }} />
        );
      })}
    </div>
  );
}

export default function InteractiveCards() {
  const t = useTranslations("InteractivePage");
  const live = [
    { href: "/interactive/mouthful", tag: t("mouthfulTag"), title: "Mouthful", body: t("mouthfulBody"), cta: t("mouthfulCta"), preview: <MouthfulPreview /> },
    { href: "/interactive/habits", tag: t("habitsTag"), title: t("habitsTitle"), body: t("habitsBody"), cta: t("habitsCta"), preview: <HabitsPreview /> },
  ];
  const soon = ["drawIt", "quit", "hundred"] as const;
  return (
    <div className="flex flex-col gap-14">
      <div className="flex flex-col gap-12">
        {live.map((c, i) => (
          <motion.div key={c.href} initial={{ opacity: 0, y: 12 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, margin: "-40px" }}
            transition={{ duration: 0.4, ease: EASE }}>
            <Link href={c.href} className="group grid items-center gap-6 md:grid-cols-2 md:gap-10">
              <div className={`rounded-2xl border border-ink/[0.08] bg-warm-dim/50 p-8 min-h-56 flex items-center justify-center transition-colors group-hover:border-ink/[0.16] ${i % 2 ? "md:order-2" : ""}`}>
                {c.preview}
              </div>
              <div className="flex flex-col gap-3">
                <p className="text-sm text-ink-soft">{c.tag}</p>
                <h2 className="font-serif text-4xl text-ink">{c.title}</h2>
                <p className="text-ink-soft leading-relaxed max-w-prose">{c.body}</p>
                <span className="mt-1 self-start h-11 inline-flex items-center rounded-[10px] bg-brand px-5 font-semibold text-white transition-colors group-hover:bg-brand-dark">{c.cta}</span>
              </div>
            </Link>
          </motion.div>
        ))}
      </div>

      <section className="flex flex-col gap-4">
        <h2 className="font-serif text-2xl text-ink">{t("soonTitle")}</h2>
        <ul className="flex flex-col divide-y divide-ink/[0.08] border-y border-ink/[0.08]">
          {soon.map((k) => (
            <li key={k} className="grid gap-1 py-4 sm:grid-cols-[14rem_minmax(0,1fr)] sm:gap-6">
              <span className="text-ink font-semibold">{t(`soon.${k}.title`)}</span>
              <span className="text-ink-soft leading-relaxed">{t(`soon.${k}.body`)}</span>
            </li>
          ))}
        </ul>
      </section>
    </div>
  );
}
