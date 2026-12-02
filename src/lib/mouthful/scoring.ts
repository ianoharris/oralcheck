/**
 * Mouthful points from real answers, with the hand-set points as a baseline.
 *
 * Each answer's hand-set points (1 common to 10 deep cut) are turned into a starting share of players: every point
 * halves it, so a 1-point answer starts 512 times as common as a 10-point one. Those shares act as BASELINE_PLAYERS
 * imaginary players. Real answers are added on top, and the points are read back from the blended shares: the most
 * common answer scores 1, and every halving below it adds a point, up to 10.
 *
 * With nobody playing yet, the result is exactly the hand-set points, so "tongue" can never look rare on day one.
 * The baseline counts as 2,000 players, so a handful of early players cannot swing a score; it takes hundreds.
 */
import type { MouthfulPrompt } from "./bank";

export const BASELINE_PLAYERS = 2000;

export type Counts = Record<string, number>; // answer name -> times chosen

export function livePoints(prompt: MouthfulPrompt, counts: Counts | undefined): Record<string, number> {
  const prior = prompt.answers.map((a) => Math.pow(2, -(a.points - 1)));
  const priorSum = prior.reduce((s, x) => s + x, 0);
  const real = prompt.answers.map((a) => Math.max(0, counts?.[a.name] ?? 0));
  const realSum = real.reduce((s, x) => s + x, 0);
  const share = prompt.answers.map((_, k) => (BASELINE_PLAYERS * (prior[k] / priorSum) + real[k]) / (BASELINE_PLAYERS + realSum));
  // Read points against what a 1-point answer's share would be, so a prompt whose easiest answer is worth 2 keeps it.
  const onePoint = (BASELINE_PLAYERS * (1 / priorSum)) / (BASELINE_PLAYERS + realSum);
  const top = Math.max(onePoint, ...share);
  const out: Record<string, number> = {};
  prompt.answers.forEach((a, k) => {
    out[a.name] = Math.min(10, Math.max(1, 1 + Math.round(Math.log2(top / share[k]))));
  });
  return out;
}
