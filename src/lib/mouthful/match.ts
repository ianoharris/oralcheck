/**
 * Mouthful answer matching, with autocorrect.
 *
 * An answer counts when, after normalizing (case, accents, punctuation, filler words like "the" or "my"), it equals
 * one of a prompt's accepted spellings, its singular or plural, or is within a small typo distance of one. The
 * distance is optimal string alignment (Levenshtein plus swapped neighbors, so "gingvia" is one edit from
 * "gingiva"). Short words get no slack, so "lip" never turns into "hip"; longer words get more.
 */
import type { MouthfulAnswer, MouthfulPrompt } from "./bank";

const FILLER = /\b(the|a|an|my|your|of the|on the|in the|el|la|los|las|o|os|as|do|da|de)\b/g;

export function normalize(s: string): string {
  return s
    .toLowerCase()
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .replace(/[’'`]/g, "")
    .replace(/[^a-z0-9 -]/g, " ")
    .replace(/-/g, " ")
    .replace(FILLER, " ")
    .replace(/\s+/g, " ")
    .trim();
}

/** Typos allowed for an accepted spelling of this many letters. */
export function allowance(len: number): number {
  if (len <= 4) return 0;
  if (len <= 8) return 1;
  if (len <= 13) return 2;
  return 3;
}

/** Optimal string alignment distance, stopping early once it passes `max`. */
export function distance(a: string, b: string, max: number): number {
  if (Math.abs(a.length - b.length) > max) return max + 1;
  const rows: number[][] = [];
  for (let i = 0; i <= a.length; i++) rows.push([i]);
  for (let j = 1; j <= b.length; j++) rows[0][j] = j;
  for (let i = 1; i <= a.length; i++) {
    let best = Infinity;
    for (let j = 1; j <= b.length; j++) {
      const cost = a[i - 1] === b[j - 1] ? 0 : 1;
      let d = Math.min(rows[i - 1][j] + 1, rows[i][j - 1] + 1, rows[i - 1][j - 1] + cost);
      if (i > 1 && j > 1 && a[i - 1] === b[j - 2] && a[i - 2] === b[j - 1]) d = Math.min(d, rows[i - 2][j - 2] + 1);
      rows[i][j] = d;
      best = Math.min(best, d);
    }
    if (best > max) return max + 1;
  }
  return rows[a.length][b.length];
}

export type Match = { answer: MouthfulAnswer; corrected: boolean };

export function matchAnswer(prompt: MouthfulPrompt, raw: string): Match | null {
  const n = normalize(raw);
  if (!n) return null;
  const forms = [n, n.replace(/s$/, ""), n.replace(/es$/, ""), `${n}s`];
  let best: { answer: MouthfulAnswer; d: number } | null = null;
  for (const answer of prompt.answers) {
    for (const alias of answer.accept) {
      const target = normalize(alias);
      if (forms.includes(target)) return { answer, corrected: false };
      const max = allowance(target.length);
      if (max === 0) continue;
      const d = Math.min(...forms.map((f) => distance(f, target, max)));
      if (d <= max && (!best || d < best.d || (d === best.d && answer.points < best.answer.points))) best = { answer, d }; // a tie never rounds up
    }
  }
  if (best) return { answer: best.answer, corrected: true };
  // Extra words around a real answer ("saliva lubrication", "my bleeding gums"): take the longest accepted term
  // of five letters or more that appears whole in what was typed.
  let within: { answer: MouthfulAnswer; len: number } | null = null;
  const padded = ` ${n} `;
  for (const answer of prompt.answers) {
    for (const alias of answer.accept) {
      const target = normalize(alias);
      if (target.length >= 5 && padded.includes(` ${target} `) && (!within || target.length > within.len)) within = { answer, len: target.length };
    }
  }
  return within ? { answer: within.answer, corrected: false } : null;
}
