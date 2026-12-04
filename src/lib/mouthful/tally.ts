/**
 * The anonymous Mouthful tally, kept in Upstash Redis (created from the Vercel dashboard, which sets the
 * KV_REST_API_URL / KV_REST_API_TOKEN variables, or UPSTASH_REDIS_REST_URL / _TOKEN). Talks to Upstash's REST API
 * with fetch, so there is no extra package.
 *
 * What is stored: for each language and prompt, how many times each accepted answer was given. Only answers that
 * matched the list are counted, by their canonical name, so nothing a person typed freely is ever stored, and
 * nothing about who played. Without the variables every call is a no-op and the game uses the hand-set points.
 */
const URL_ = process.env.KV_REST_API_URL || process.env.UPSTASH_REDIS_REST_URL;
const TOKEN = process.env.KV_REST_API_TOKEN || process.env.UPSTASH_REDIS_REST_TOKEN;

export const tallyEnabled = Boolean(URL_ && TOKEN);
const key = (locale: string, promptId: string) => `mouthful:v1:${locale}:${promptId}`;

async function call(commands: (string | number)[][]): Promise<unknown[] | null> {
  if (!URL_ || !TOKEN) return null;
  try {
    const res = await fetch(`${URL_}/pipeline`, {
      method: "POST",
      headers: { Authorization: `Bearer ${TOKEN}`, "Content-Type": "application/json" },
      body: JSON.stringify(commands),
      cache: "no-store",
    });
    if (!res.ok) return null;
    const out = (await res.json()) as { result?: unknown; error?: string }[];
    return out.map((r) => r.result ?? null);
  } catch {
    return null;
  }
}

export async function recordAnswer(locale: string, promptId: string, answerName: string): Promise<boolean> {
  const r = await call([["HINCRBY", key(locale, promptId), answerName, 1]]);
  return r !== null;
}

/** Counts for several prompts at once: { promptId: { answerName: count } }. */
export async function readCounts(locale: string, promptIds: string[]): Promise<Record<string, Record<string, number>>> {
  const r = await call(promptIds.map((id) => ["HGETALL", key(locale, id)]));
  const out: Record<string, Record<string, number>> = {};
  promptIds.forEach((id, k) => {
    const flat = (r?.[k] as string[] | null) ?? [];
    const counts: Record<string, number> = {};
    for (let i = 0; i + 1 < flat.length; i += 2) counts[flat[i]] = Number(flat[i + 1]) || 0;
    out[id] = counts;
  });
  return out;
}

/* ---------- Daily score distribution (anonymous): for each game day, how many players finished with each total. ---------- */

const scoresKey = (day: number) => `mouthful:v1:scores:${day}`;

export async function recordScore(day: number, total: number): Promise<boolean> {
  const r = await call([["HINCRBY", scoresKey(day), String(total), 1], ["EXPIRE", scoresKey(day), 60 * 60 * 24 * 120]]);
  return r !== null;
}

/** { total: players } for one game day. */
export async function readScores(day: number): Promise<Record<string, number>> {
  const r = await call([["HGETALL", scoresKey(day)]]);
  const flat = (r?.[0] as string[] | null) ?? [];
  const out: Record<string, number> = {};
  for (let i = 0; i + 1 < flat.length; i += 2) out[flat[i]] = Number(flat[i + 1]) || 0;
  return out;
}

/* ---------- Cache for the AI answer check, so one typed answer to one prompt is judged once and scores the same for
 * everyone. The key is the normalized text (lowercase letters and spaces only), never anything about the player. ---------- */

const judgeKey = (locale: string, promptId: string, norm: string) => `mouthful:v1:judge:${locale}:${promptId}:${norm}`;

export async function readJudgement(locale: string, promptId: string, norm: string): Promise<string | null> {
  const r = await call([["GET", judgeKey(locale, promptId, norm)]]);
  return (r?.[0] as string | null) ?? null;
}

export async function saveJudgement(locale: string, promptId: string, norm: string, json: string): Promise<void> {
  await call([["SET", judgeKey(locale, promptId, norm), json, "EX", 60 * 60 * 24 * 90]]);
}
