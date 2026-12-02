"use client";

import { useTranslations } from "next-intl";
import { motion } from "framer-motion";
import { Link } from "@/i18n/navigation";

const WORDS: [string, number][] = [["tongue", 1], ["gums", 2], ["tonsils", 4], ["gingiva", 7], ["oropharynx", 9]];

function MouthfulPreview() {
  return (
    <div className="flex flex-col gap-1.5" aria-hidden>
      {WORDS.map(([w, p], i) => (
        <motion.div key={w} initial={{ opacity: 0, x: -12 }} whileInView={{ opacity: 1, x: 0 }} viewport={{ once: true }}
          transition={{ delay: 0.15 + i * 0.09, duration: 0.35, ease: "easeOut" }}
          className="flex items-center gap-3">
          <span className="font-serif text-xl w-7 text-right tabular-nums text-brand">{p}</span>
          <span className="w-32 sm:w-40 shrink-0">
            <motion.span initial={{ width: 0 }} whileInView={{ width: `${p * 10}%` }} viewport={{ once: true }}
              transition={{ delay: 0.3 + i * 0.09, duration: 0.6, ease: "easeOut" }}
              className={`block h-2 rounded-full ${p >= 8 ? "bg-ink" : p >= 5 ? "bg-accent" : "bg-brand/60"}`} />
          </span>
          <span className="text-sm text-ink-soft">{w}</span>
        </motion.div>
      ))}
    </div>
  );
}

function HabitsPreview() {
  return (
    <div className="flex flex-wrap gap-[3px] max-w-[15rem]" aria-hidden>
      {Array.from({ length: 60 }, (_, k) => (
        <motion.span key={k} initial={{ opacity: 0, y: -8 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }}
          transition={{ delay: 0.1 + k * 0.012, duration: 0.25 }}
          className={k % 4 === 3 ? "block w-[10px] h-[14px] rounded-[2px] bg-accent" : "block w-[10px] h-[15px] rounded-[3px] bg-brand/70"} />
      ))}
    </div>
  );
}

export default function InteractiveCards() {
  const t = useTranslations("InteractivePage");
  const cards = [
    { href: "/interactive/mouthful", tag: t("mouthfulTag"), title: "Mouthful", body: t("mouthfulBody"), cta: t("mouthfulCta"), preview: <MouthfulPreview /> },
    { href: "/interactive/habits", tag: t("habitsTag"), title: t("habitsTitle"), body: t("habitsBody"), cta: t("habitsCta"), preview: <HabitsPreview /> },
  ];
  return (
    <div className="grid gap-5 md:grid-cols-2">
      {cards.map((c, i) => (
        <motion.div key={c.href} initial={{ opacity: 0, y: 24 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, margin: "-40px" }}
          transition={{ duration: 0.45, ease: "easeOut", delay: i * 0.08 }}>
          <Link href={c.href}
            className="group h-full rounded-3xl border border-warm-dim bg-warm-dim/60 p-7 flex flex-col gap-5 hover:border-brand/40 hover:shadow-md hover:-translate-y-0.5 transition-[border-color,box-shadow,transform] duration-200">
            <span className="self-start text-xs font-semibold uppercase tracking-wider text-brand bg-brand-soft px-2 py-0.5 rounded-full">{c.tag}</span>
            <div className="min-h-36 flex items-center">{c.preview}</div>
            <h2 className="font-serif text-3xl text-ink group-hover:text-brand transition-colors">{c.title}</h2>
            <p className="text-ink-soft leading-relaxed flex-1">{c.body}</p>
            <span className="font-semibold text-brand group-hover:underline">{c.cta}</span>
          </Link>
        </motion.div>
      ))}
    </div>
  );
}
