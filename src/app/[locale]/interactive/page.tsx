import type { Metadata } from "next";
import { getTranslations } from "next-intl/server";
import FadeUp from "@/components/FadeUp";
import InteractiveCards from "@/components/interactive/InteractiveCards";
import { localizedAlternates } from "@/lib/pageMetadata";

type Props = { params: Promise<{ locale: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "InteractiveMeta" });
  return { title: t("title"), description: t("description"), alternates: localizedAlternates(locale, "/interactive") };
}

export default async function InteractivePage({ params }: Props) {
  const { locale } = await params;
  const t = await getTranslations({ locale, namespace: "InteractivePage" });
  return (
    <div className="max-w-5xl mx-auto px-5 py-10 sm:py-16 flex flex-col gap-10">
      <FadeUp>
        <div className="max-w-2xl flex flex-col gap-3">
          <h1 className="font-serif text-4xl sm:text-5xl text-ink">{t("heading")}</h1>
          <p className="text-ink-soft text-lg leading-relaxed">{t("subheading")}</p>
        </div>
      </FadeUp>
      <InteractiveCards />
    </div>
  );
}
