import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import HabitCounter from "@/components/interactive/HabitCounter";
import FadeUp from "@/components/FadeUp";
import { localizedAlternates } from "@/lib/pageMetadata";
import { Link } from "@/i18n/navigation";

type Props = { params: Promise<{ locale: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "HabitsMeta" });
  return { title: t("title"), description: t("description"), alternates: localizedAlternates(locale, "/interactive/habits") };
}

export default async function HabitsPage({ params }: Props) {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "Habits" });
  const tp = await getTranslations({ locale, namespace: "InteractivePage" });
  return (
    <div className="max-w-6xl mx-auto px-5 py-10 sm:py-14 flex flex-col gap-8">
      <Link href="/interactive" className="text-sm font-semibold text-brand hover:text-brand-dark self-start">{tp("back")}</Link>
      <FadeUp>
        <div className="max-w-2xl flex flex-col gap-3">
          <p className="text-sm font-semibold text-brand">{t("kicker")}</p>
          <h1 className="font-serif text-4xl sm:text-6xl text-ink leading-[1.02] text-balance">{t("title")}</h1>
          <p className="text-lg text-ink-soft leading-relaxed">{t("lede")}</p>
        </div>
      </FadeUp>
      <HabitCounter />
    </div>
  );
}
