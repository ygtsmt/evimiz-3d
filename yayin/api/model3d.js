// Urun fotografindan gercek 3D model (fal.ai uzerinden Tripo). Sayfa: POST {resim} -> {id}; GET ?id= -> {durum} ya da {glb}.
// Anahtar yalniz Vercel ortam degiskeninde durur: FAL_KEY. Yoksa 503 doner. Bir model ~0,30 $; gunde en fazla GUNLUK model.
import { get, put } from '@vercel/blob';
const YEREL = ['http://localhost:8130', 'http://localhost:8123'], GUNLUK = 20, SINIR = 3_000_000;
const UC = 'https://queue.fal.run/tripo3d/h3.1', MODEL = UC + '/image-to-3d';
const AYAR = { face_limit: 40000, texture: true, pbr: true, texture_quality: 'standard', geometry_quality: 'standard', auto_size: false, enable_safety_checker: true };

function izin(q) {   // yalniz bu sayfa ve evdeki bilgisayardaki surum (_claude.js ile ayni)
  const o = q.headers.get('origin'), h = q.headers.get('x-forwarded-host') || q.headers.get('host'), s = q.headers.get('sec-fetch-site');
  if (YEREL.includes(o)) return { 'Access-Control-Allow-Origin': o, 'Access-Control-Allow-Methods': 'GET, POST', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '86400', Vary: 'Origin' };
  if (s !== 'same-origin') return null; try { if (o && new URL(o).host !== h) return null; } catch { return null; } return { 'Cross-Origin-Resource-Policy': 'same-origin' };
}
const yaz = (b, veri, kod = 200) => Response.json(veri, { status: kod, headers: { 'Cache-Control': 'no-store', ...b } });
const fal = (u, g) => fetch(u, { method: g ? 'POST' : 'GET', headers: { Authorization: 'Key ' + process.env.FAL_KEY, 'Content-Type': 'application/json' }, body: g && JSON.stringify(g), signal: AbortSignal.timeout(20000) });
async function sayac() {   // bugun kac model yapildi; doluysa false
  const y = `model3d/${new Date().toISOString().slice(0, 10)}.json`, r = await get(y, { access: 'private', useCache: false }).catch(() => null), n = r?.stream ? +(await new Response(r.stream).text()) || 0 : 0;
  if (n >= GUNLUK) return false; await put(y, String(n + 1), { access: 'private', addRandomSuffix: false, allowOverwrite: true, contentType: 'application/json' }); return true;
}
// fotograf: herkese acik https adresi ya da kucuk bir data:image adresi
const resimMi = r => typeof r === 'string' && r.length < SINIR && (/^data:image\/(?:jpeg|png|webp);base64,[\w+/]+=*$/.test(r) || /^https:\/\/[^\s"'<>]{4,2000}$/.test(r) && !/^https:\/\/(?:localhost|127\.|10\.|192\.168\.|\[)/i.test(r));
const hataAl = async q => { const t = await q.text().catch(() => ''); return /balance|credit|billing|payment|exhausted|locked/i.test(t) ? 'fal.ai hesabında bakiye bitmiş.' : q.status === 401 || q.status === 403 ? '3D model anahtarı kabul edilmedi.' : q.status === 422 ? 'Bu fotoğraftan model yapılamadı, başka bir fotoğraf dene.' : '3D model şu an yapılamıyor, birazdan tekrar dene.'; };
const sar = f => async q => { const b = izin(q); if (!b) return Response.json({ hata: 'olmaz' }, { status: 403 }); try { return await f(q, b); } catch (e) { console.error('model3d', e?.name, e?.message); return yaz(b, { hata: '3D model şu an yapılamıyor, birazdan tekrar dene.' }, 502); } };

export const OPTIONS = sar(async (q, b) => new Response(null, { status: 204, headers: b }));
export const POST = sar(async (q, b) => {
  if (!process.env.FAL_KEY) return yaz(b, { hata: 'Gerçek 3D henüz açılmadı.', kapali: 1 }, 503);
  if (+(q.headers.get('content-length') || 0) > SINIR) return yaz(b, { hata: 'Fotoğraf çok büyük.' }, 413);
  const g = await q.json().catch(() => null); if (!resimMi(g?.resim)) return yaz(b, { hata: 'olmaz' }, 400);
  if (!await sayac()) return yaz(b, { hata: `Bugünlük ${GUNLUK} model hakkı doldu, yarın yeniden dene.` }, 429);
  const r = await fal(MODEL, { ...AYAR, image_url: g.resim }); if (!r.ok) return yaz(b, { hata: await hataAl(r) }, 502);
  const id = (await r.json()).request_id; return /^[\w-]{8,64}$/.test(id || '') ? yaz(b, { id }) : yaz(b, { hata: '3D model başlatılamadı.' }, 502);
});
export const GET = sar(async (q, b) => {
  if (!process.env.FAL_KEY) return yaz(b, { hata: 'Gerçek 3D henüz açılmadı.', kapali: 1 }, 503);
  const id = new URL(q.url).searchParams.get('id') || ''; if (!/^[\w-]{8,64}$/.test(id)) return yaz(b, { hata: 'olmaz' }, 400);
  const s = await fal(`${UC}/requests/${id}/status`); if (!s.ok) return yaz(b, { hata: s.status === 404 ? 'Bu model bulunamadı, yeniden başlat.' : await hataAl(s) }, 502);
  const d = await s.json(); if (d.status === 'IN_QUEUE' || d.status === 'IN_PROGRESS') return yaz(b, { durum: d.status === 'IN_QUEUE' ? 'sira' : 'yapiliyor', sira: d.queue_position ?? null });
  if (d.status !== 'COMPLETED') return yaz(b, { hata: 'Olmadı, tekrar dene.' }, 502);
  const r = await fal(`${UC}/requests/${id}`); if (!r.ok) return yaz(b, { hata: r.status === 422 ? 'Bu fotoğraftan model yapılamadı, başka bir fotoğraf dene.' : 'Olmadı, tekrar dene.' }, 502);
  const o = await r.json(), u = o?.model_mesh?.url || o?.model_urls?.glb?.url || o?.model_urls?.pbr_model?.url; return /^https:\/\/[\w.-]+\.fal\.(?:media|ai|run)\//.test(u || '') ? yaz(b, { glb: u }) : yaz(b, { hata: 'Olmadı, tekrar dene.' }, 502);
});
