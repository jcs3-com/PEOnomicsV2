/* POST /api/survey — anonymous employment-cost and PEO survey.
   Stores allowlisted answer codes and the date in D1 (binding SURVEY_DB).
   Never stores IP, user agent, free text or any contact detail. */
import { rateLimited } from '../lib/ratelimit.js';
import { QUESTIONS } from '../lib/survey-schema.js';

const out = (status, body) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });

export function clean(answers) {
  if (!answers || typeof answers !== 'object') return null;
  const s = answers.status, r = {};
  for (const [k, q] of Object.entries(QUESTIONS)) {
    const asked = !q.show || q.show === s || (q.show === 'user' && (s === 'current' || s === 'former'));
    if (!asked) { if (k in answers) return null; continue; }
    if (!q.values.includes(answers[k])) return null;
    r[k] = answers[k];
  }
  return Object.keys(answers).every(k => k in QUESTIONS) ? r : null;
}

export async function onRequestPost({ request, env }) {
  const self = new URL(request.url).origin;
  if (request.headers.get('origin') !== self) return out(403, { ok: false });
  if (!env || !env.SURVEY_DB) return out(503, { ok: false });
  const text = await request.text();
  if (text.length > 2000) return out(413, { ok: false });
  let body; try { body = JSON.parse(text); } catch { return out(400, { ok: false }); }
  const a = clean(body && body.answers);
  if (!a) return out(400, { ok: false });
  if (await rateLimited('survey', request.headers.get('cf-connecting-ip') || '', { limit: 10, windowMs: 60 * 60 * 1000, origin: self })) return out(429, { ok: false });
  if (body.website || !(body.ms > 4000)) return out(201, { ok: true }); // bots: accept, don't store
  try {
    await env.SURVEY_DB.prepare('INSERT INTO responses (day, version, answers) VALUES (?1, ?2, ?3)').bind(new Date().toISOString().slice(0, 10), '2026-pilot-2', JSON.stringify(a)).run();
  } catch { return out(500, { ok: false }); }
  return out(201, { ok: true });
}
