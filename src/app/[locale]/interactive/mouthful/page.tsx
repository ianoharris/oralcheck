import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import Mouthful from "@/components/interactive/Mouthful";
import { localizedAlternates } from "@/lib/pageMetadata";
import { Link } from "@/i18n/navigation";

type Props = { params: Promise<{ locale: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "MouthfulMeta" });
  return { title: t("title"), description: t("description"), alternates: localizedAlternates(locale, "/interactive/mouthful") };
}

export default async function MouthfulPage({ params }: Props) {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "InteractivePage" });
  return (
    <div className="max-w-3xl mx-auto px-5 py-10 sm:py-14 flex flex-col gap-6">
      <Link href="/interactive" className="text-sm font-semibold text-brand hover:text-brand-dark self-start">{t("back")}</Link>
      {locale !== "en" && <p className="rounded-2xl bg-warm-dim px-4 py-3 text-sm text-ink-soft">{t("englishOnly")}</p>}
      <Mouthful />
    </div>
  );
}
