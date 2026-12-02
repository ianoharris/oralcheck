/**
 * Puts a language's Mouthful bank on top of the English one. Points, sources and the English spellings all stay;
 * the prompt text, answer names and facts change, and the language's own spellings are added. Every answer keeps
 * its English name as `key`, which is what the anonymous tally counts, so all languages score from one bank.
 * Anything missing in a translation falls back to English rather than disappearing.
 */
import type { MouthfulAnswer, MouthfulPrompt } from "./bank";
import { ES } from "./bank.es";
import { PT } from "./bank.pt";

/** promptId -> [topic, prompt, { englishAnswerName: [name, fact, ...accepted] }] */
export type LocalBank = Record<string, [string, string, Record<string, string[]>]>;

const BANKS: Record<string, LocalBank> = { es: ES, pt: PT };

export function localize(prompts: MouthfulPrompt[], locale: string): MouthfulPrompt[] {
  const bank = BANKS[locale];
  return prompts.map((p) => {
    const answers = p.answers.map((a): MouthfulAnswer => ({ ...a, key: a.name }));
    if (!bank?.[p.id]) return { ...p, answers };
    const [topic, prompt, local] = bank[p.id];
    return {
      ...p, topic, prompt,
      answers: answers.map((a) => {
        const l = local[a.name];
        if (!l) return a;
        const [name, fact, ...accept] = l;
        return { ...a, name, fact: fact || a.fact, accept: [name, ...accept, ...a.accept] };
      }),
    };
  });
}
