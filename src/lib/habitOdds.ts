/**
 * Odds of head and neck cancer (oral cavity, pharynx, larynx combined) by how much a person smokes and drinks a day,
 * against people who do neither. Used by the habit counter (/interactive/habits).
 *
 * Source: Hashibe M, et al. Interaction between tobacco and alcohol use and the risk of head and neck cancer:
 * pooled analysis in the International Head and Neck Cancer Epidemiology (INHANCE) consortium.
 * Cancer Epidemiol Biomarkers Prev 2009;18(2):541-550. Table 3. 10,851 cases, 15,751 controls, 17 studies.
 * Adjusted for age, sex, education, race/ethnicity and study center. One drink = 15.6 mL of ethanol.
 * The tobacco groups include cigars, pipes and smokeless tobacco as well as cigarettes.
 *
 * These are odds ratios for groups, not anyone's personal risk. The table has no category for fewer than one
 * drink a day; light drinking is placed in the nearest group, "up to 2 a day", and the page says so.
 */
export const HABIT_ODDS_SOURCE = {
  name: "Hashibe et al., Cancer Epidemiology, Biomarkers & Prevention 2009 (INHANCE), Table 3",
  url: "https://pmc.ncbi.nlm.nih.gov/articles/PMC3051410/",
  lastVerified: "2026-12-01",
  cases: 10851,
  controls: 15751,
} as const;

export type SmokeBand = "never" | "some" | "pack";
export type DrinkBand = "never" | "light" | "heavy";

export const SMOKE_BANDS: SmokeBand[] = ["never", "some", "pack"];
export const DRINK_BANDS: DrinkBand[] = ["never", "light", "heavy"];

/** [odds ratio, 95% CI low, 95% CI high]; the reference cell has no interval. */
export const HABIT_ODDS: Record<SmokeBand, Record<DrinkBand, [number, number | null, number | null]>> = {
  never: { never: [1.0, null, null], light: [1.03, 0.84, 1.25], heavy: [1.91, 1.27, 2.87] },
  some: { never: [2.2, 1.57, 3.09], light: [3.09, 2.13, 4.5], heavy: [9.92, 6.36, 15.46] },
  pack: { never: [4.15, 2.44, 7.07], light: [4.81, 3.21, 7.2], heavy: [14.23, 8.3, 24.4] },
};

/** Cigarettes a day: none, 1 to 20 (up to a pack), more than 20. */
export function smokeBand(perWeek: number): SmokeBand {
  const perDay = perWeek / 7;
  return perDay <= 0 ? "never" : perDay <= 20 ? "some" : "pack";
}

/** Drinks a day: none, under 3 ("up to 2 a day" in the study), 3 or more. */
export function drinkBand(perWeek: number): DrinkBand {
  const perDay = perWeek / 7;
  return perDay <= 0 ? "never" : perDay < 3 ? "light" : "heavy";
}

/** Physical constants for the pile comparisons. A US 12 oz can is 4.83 in (12.27 cm) tall; a king-size cigarette is 84 mm. */
export const CAN_HEIGHT_M = 0.1227;
export const CIGARETTE_LENGTH_M = 0.084;
/** A US standard drink holds 0.6 fl oz (14 g) of pure alcohol (NIAAA). */
export const ALCOHOL_PER_DRINK_L = 0.6 * 0.0295735;
export const WEEKS_PER_YEAR = 52.18;

/** Heights in meters, for "stacked, that is N times ..." */
export const LANDMARKS: { key: string; meters: number }[] = [
  { key: "liberty", meters: 93 },
  { key: "washington", meters: 169 },
  { key: "eiffel", meters: 330 },
  { key: "empire", meters: 381 },
];
