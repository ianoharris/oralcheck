"use client";

import Image from "next/image";
import { useSyncExternalStore } from "react";
import { useTranslations } from "next-intl";
import { motion } from "framer-motion";
import { Link } from "@/i18n/navigation";
import { HabitsPreview, MouthfulPreview } from "@/components/interactive/InteractiveCards";
import { dayNumber } from "@/lib/mouthful/bank";

const EASE = [0.22, 1, 0.36, 1] as const;
const noop = () => () => {};

/**
 * "New on OralCheck": the band under the hero (Ian, 4 Dec 2026, chose scrolling over a rotating hero). Four rows that
 * rise in once as they scroll into view: Mouthful, the habit counter, the WDA write-up in The Drill, and the methods.
 * The hero above keeps its single job, the screener. The WDA row says "wrote about", never "endorsed"; the article is
 * members-only, so it links to wda.org and quotes only the headline.
 */
export default function NewOnOralCheck() {
  const t = useTranslations("NewOn");
  const day = useSyncExternalStore(noop, () => dayNumber(), () => 1);

  const rows = [
    {
      key: "mouthful", tag: t("mouthfulTag", { day }), title: t("mouthfulTitle"), body: t("mouthfulBody"),
      cta: t("mouthfulCta"), href: "/interactive/mouthful", visual: <MouthfulPreview />,
    },
    {
      key: "habits", tag: t("habitsTag"), title: t("habitsTitle"), body: t("habitsBody"),
      cta: t("habitsCta"), href: "/interactive/habits", visual: <HabitsPreview />,
    },
    {
      key: "drill", tag: t("drillTag"), title: t("drillTitle"), body: t("drillBody"),
      cta: t("drillCta"), href: "https://www.wda.org/", external: true,
      visual: (
        <figure className="w-full max-w-sm flex flex-col gap-5">
          <Image src="/logos/wda.png" alt={t("wdaAlt")} width={160} height={80} className="h-14 w-auto self-start object-contain" />
          <blockquote className="font-serif text-2xl sm:text-3xl leading-tight text-ink">&ldquo;{t("drillHeadline")}&rdquo;</blockquote>
          <figcaption className="text-sm text-ink-soft">{t("drillSource")}</figcaption>
        </figure>
      ),
    },
    {
      key: "methods", tag: t("methodsTag"), title: t("methodsTitle"), body: t("methodsBody"),
      cta: t("methodsCta"), href: "/methods",
      visual: (
        <ul className="w-full max-w-sm flex flex-col divide-y divide-ink/[0.08]" aria-label={t("methodsListLabel")}>
          {["American Cancer Society", "National Cancer Institute", "Oral Cancer Foundation", "CDC"].map((s, i) => (
            <motion.li key={s} initial={{ opacity: 0, x: -8 }} whileInView={{ opacity: 1, x: 0 }} viewport={{ once: true }}
              transition={{ delay: 0.15 + i * 0.08, duration: 0.35, ease: EASE }}
              className="flex items-center justify-between gap-4 py-3">
              <span className="text-ink">{s}</span>
              <span aria-hidden className="h-2 w-2 rounded-full bg-brand" />
            </motion.li>
          ))}
        </ul>
      ),
    },
  ];

  return (
    <section className="max-w-6xl mx-auto px-5 py-20 sm:py-24 flex flex-col gap-16 sm:gap-20" aria-labelledby="new-on-heading">
      <motion.h2 id="new-on-heading" initial={{ opacity: 0, y: 12 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true }}
        transition={{ duration: 0.45, ease: EASE }} className="font-serif text-3xl sm:text-4xl text-ink">
        {t("heading")}
      </motion.h2>
      {rows.map((r, i) => {
        const button = "self-start h-11 inline-flex items-center rounded-[10px] bg-brand px-5 font-semibold text-white transition-colors hover:bg-brand-dark";
        return (
          <motion.div key={r.key} initial={{ opacity: 0, y: 24 }} whileInView={{ opacity: 1, y: 0 }} viewport={{ once: true, margin: "-80px" }}
            transition={{ duration: 0.55, ease: EASE }} className="grid items-center gap-8 md:grid-cols-2 md:gap-14">
            <div className={`rounded-2xl border border-ink/[0.08] bg-warm-dim/50 p-8 sm:p-10 min-h-60 flex items-center justify-center ${i % 2 ? "md:order-2" : ""}`}>
              {r.visual}
            </div>
            <div className="flex flex-col gap-3">
              <p className="text-sm text-ink-soft">{r.tag}</p>
              <h3 className="font-serif text-3xl sm:text-4xl leading-tight text-ink text-balance">{r.title}</h3>
              <p className="text-ink-soft leading-relaxed max-w-prose">{r.body}</p>
              {r.external
                ? <a href={r.href} target="_blank" rel="noopener noreferrer" className={`mt-2 ${button}`}>{r.cta}</a>
                : <Link href={r.href} className={`mt-2 ${button}`}>{r.cta}</Link>}
            </div>
          </motion.div>
        );
      })}
    </section>
  );
}
