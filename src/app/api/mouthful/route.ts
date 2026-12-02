import { PROMPTS } from "@/lib/mouthful/bank";
import { readCounts, recordAnswer, tallyEnabled } from "@/lib/mouthful/tally";
import { checkRateLimit, getIp } from "@/lib/rateLimit";
import { routing } from "@/i18n/routing";

/**
 * GET  /api/mouthful?locale=en&ids=a,b,c  -> { enabled, counts: { id: { answer: n } } }
 * POST /api/mouthful { locale, promptId, answer } -> counts one accepted answer.
 * Only a prompt id and an accepted answer's name from the bank are ever stored. See src/lib/mouthful/tally.ts.
 */
const BY_ID = new Map(PROMPTS.map((p) => [p.id, p]));
const LOCALES = new Set<string>(routing.locales);

export async function GET(req: Request) {
  const url = new URL(req.url);
  const locale = LOCALES.has(url.searchParams.get("locale") ?? "") ? url.searchParams.get("locale")! : "en";
  const ids = (url.searchParams.get("ids") ?? "").split(",").filter((id) => BY_ID.has(id)).slice(0, 14);
  if (!tallyEnabled || !ids.length) return Response.json({ enabled: tallyEnabled, counts: {} });
  const counts = await readCounts(locale, ids);
  return Response.json({ enabled: true, counts }, { headers: { "cache-control": "public, s-maxage=120, stale-while-revalidate=600" } });
}

export async function POST(req: Request) {
  if (!checkRateLimit(`mouthful:${getIp(req)}`, 40).allowed) return Response.json({ ok: false }, { status: 429 });
  let body: { locale?: string; promptId?: string; answer?: string };
  try { body = await req.json(); } catch { return Response.json({ ok: false }, { status: 400 }); }
  const prompt = body.promptId ? BY_ID.get(body.promptId) : undefined;
  const locale = LOCALES.has(body.locale ?? "") ? body.locale! : "en";
  if (!prompt || !prompt.answers.some((a) => a.name === body.answer)) return Response.json({ ok: false }, { status: 400 });
  const ok = await recordAnswer(locale, prompt.id, body.answer!);
  return Response.json({ ok });
}
