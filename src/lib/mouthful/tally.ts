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
