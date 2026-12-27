// Fotograf okuyan adreslerin ortak kismi (kapi.js, doseme.js). Alt cizgiyle basladigi icin kendisi adres olmaz.
// Anahtar yalniz Vercel ortam degiskeninde durur: ANTHROPIC_API_KEY. Yoksa 503 doner, sayfa elle yola gecer.
import Anthropic from '@anthropic-ai/sdk';
import { get, put } from '@vercel/blob';
const YEREL = 'http://localhost:8130', SINIR = 2_500_000, GUNLUK = 40;   // GUNLUK: sitenin sifresi yok, harcama sinirsiz olmasin

function izin(q) {   // yalniz bu sayfa ve evdeki bilgisayardaki surum (ortak.js ile ayni)
  const o = q.headers.get('origin'), h = q.headers.get('x-forwarded-host') || q.headers.get('host'), s = q.headers.get('sec-fetch-site');
  if (o === YEREL) return { 'Access-Control-Allow-Origin': YEREL, 'Access-Control-Allow-Methods': 'POST', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '86400', Vary: 'Origin' };
  if (s !== 'same-origin') return null; try { if (o && new URL(o).host !== h) return null; } catch { return null; } return { 'Cross-Origin-Resource-Policy': 'same-origin' };
}
const yaz = (b, veri, kod = 200) => Response.json(veri, { status: kod, headers: { 'Cache-Control': 'no-store', ...b } });
async function sayac() {   // bugun kac fotograf okundu; doluysa false
  const y = `kapi/${new Date().toISOString().slice(0, 10)}.json`, r = await get(y, { access: 'private', useCache: false }).catch(() => null), n = r?.stream ? +(await new Response(r.stream).text()) || 0 : 0;
  if (n >= GUNLUK) return false; await put(y, String(n + 1), { access: 'private', addRandomSuffix: false, allowOverwrite: true, contentType: 'application/json' }); return true;
}

async function sor(T, resim, w, h) {
  const c = new Anthropic({ timeout: 100_000, maxRetries: 1 });
  const r = await c.beta.messages.create({ model: 'claude-opus-5-6', max_tokens: 16000, betas: ['server-side-fallback-2026-07-01'], fallbacks: 'default', output_config: { effort: 'medium', format: { type: 'json_schema', schema: T.sema } }, system: T.talimat,
    messages: [{ role: 'user', content: [{ type: 'image', source: { type: 'base64', media_type: 'image/jpeg', data: resim } }, { type: 'text', text: `The image is ${w} x ${h} pixels. ${T.soru}` }] }] });
  console.log(T.ad, r.model, r.stop_reason, r.usage?.input_tokens, r.usage?.output_tokens); if (r.stop_reason === 'refusal') return false; if (r.stop_reason !== 'end_turn') return null;
  try { return JSON.parse(r.content.filter(b => b.type === 'text').at(-1).text); } catch { return null; }
}
const sar = (ad, f) => async q => { const b = izin(q); if (!b) return Response.json({ hata: 'olmaz' }, { status: 403 }); try { return await f(q, b); } catch (e) {
  console.error(ad, e?.name, e?.status, e?.message); const k = e instanceof Anthropic.AuthenticationError || e instanceof Anthropic.PermissionDeniedError ? 'Claude anahtarı kabul edilmedi.' : e instanceof Anthropic.RateLimitError ? 'Claude şu an yoğun, birkaç dakika sonra dene.' : /credit|billing/i.test(e?.message || '') ? 'Claude hesabında bakiye bitmiş.' : 'Fotoğrafı okuyamadım, birazdan yeniden dene.'; return yaz(b, { hata: k }, 502); } };

/** T: { ad, talimat, sema, soru } -> adresin OPTIONS ve POST islevleri. Gunluk sinir hepsi icin ortaktir */
export const okuyucu = T => ({
  OPTIONS: sar(T.ad, async (q, b) => new Response(null, { status: 204, headers: b })),
  POST: sar(T.ad, async (q, b) => {   // govde: {resim: base64 jpeg, w, h}
  if (!process.env.ANTHROPIC_API_KEY) return yaz(b, { hata: 'Fotoğraf okuma henüz açılmadı.', kapali: 1 }, 503);
  if (+(q.headers.get('content-length') || 0) > SINIR) return yaz(b, { hata: 'Fotoğraf çok büyük.' }, 413);
  const g = await q.json().catch(() => null), w = g?.w | 0, h = g?.h | 0; if (typeof g?.resim !== 'string' || g.resim.length > SINIR || !/^\/9j\/[\w+/]+=*$/.test(g.resim) || w < 60 || h < 60 || w > 2000 || h > 2000) return yaz(b, { hata: 'olmaz' }, 400);
  if (!await sayac()) return yaz(b, { hata: 'Bugünlük fotoğraf hakkı doldu, yarın yeniden dene.' }, 429);
  const r = await sor(T, g.resim, w, h) ?? await sor(T, g.resim, w, h); return r ? yaz(b, r) : yaz(b, { hata: 'Bu fotoğrafı okuyamadım, başka bir fotoğraf dene.' }, 502);
}),
});
