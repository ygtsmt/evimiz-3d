// Kaydedilen secenekler herkeste ayni gorunsun. liste.json: [{id, ad, r, t}]; her secenegin govdesi (gzip json) ayri dosya.
import { BlobNotFoundError, get, head, put } from '@vercel/blob';
const L = 'ortak/liste.json', YEREL = 'http://localhost:8130', SINIR = 4_400_000, EN = 300, ID = /^[0-9a-f-]{36}$/;
const O = { access: 'private', addRandomSuffix: false };

function izin(q) {   // yalniz bu sayfa ve evdeki bilgisayardaki surum
  const o = q.headers.get('origin'), h = q.headers.get('x-forwarded-host') || q.headers.get('host'), s = q.headers.get('sec-fetch-site');
  if (o === YEREL) return { 'Access-Control-Allow-Origin': YEREL, 'Access-Control-Allow-Methods': 'GET, POST, DELETE', 'Access-Control-Allow-Headers': 'Content-Type', 'Access-Control-Max-Age': '86400', Vary: 'Origin' };
  if (s !== 'same-origin') return null; try { if (o && new URL(o).host !== h) return null; } catch { return null; } return { 'Cross-Origin-Resource-Policy': 'same-origin' };
}
const yaz = (b, veri, kod = 200) => Response.json(veri, { status: kod, headers: { 'Cache-Control': 'no-store', ...b } });
const oku = async () => { const r = await get(L, { access: 'private', useCache: false }); return r?.stream ? JSON.parse(await new Response(r.stream).text()) : []; };
const etiket = () => head(L).then(h => h.etag, e => { if (e instanceof BlobNotFoundError) return null; throw e; });   // get'in verdigi etiket yazmada kabul edilmiyor
// iki kisi ayni anda kaydederse biri digerini ezmesin: dosya arada degistiyse yeniden okuyup dene
async function degis(f) { for (let i = 0; ; i++) { const e = await etiket(), y = f(await oku());   /* once etiket: arada degisirse yazma reddedilir, yeniden denenir */  try { await put(L, JSON.stringify(y), { ...O, contentType: 'application/json', ...(e ? { allowOverwrite: true, ifMatch: e } : { allowOverwrite: false }) }); return y; } catch (x) { if (i > 5) throw x; await new Promise(c => setTimeout(c, 120 + Math.random() * 400 * (i + 1))); } } }
const sar = f => async q => { const b = izin(q); if (!b) return Response.json({ hata: 'olmaz' }, { status: 403 }); try { return await f(q, b, new URL(q.url).searchParams); } catch (e) { console.error('ortak', e?.name, e?.message); return yaz(b, { hata: 'Ortak kayıtlara ulaşamadım, birazdan yeniden dene.' }, 502); } };

export const OPTIONS = sar(async (q, b) => new Response(null, { status: 204, headers: b }));
export const GET = sar(async (q, b, a) => {
  const id = a.get('id'); if (id === null) return yaz(b, await oku()); if (!ID.test(id)) return yaz(b, { hata: 'olmaz' }, 400);
  const r = await get(`ortak/${id}.gz`, { access: 'private' }); if (!r?.stream) return yaz(b, { hata: 'Bu seçenek bulunamadı.' }, 404);
  return new Response(r.stream, { headers: { 'Content-Type': 'application/octet-stream', 'X-Content-Type-Options': 'nosniff', 'Cache-Control': 'private, max-age=31536000, immutable', ...b } });
});
export const POST = sar(async (q, b) => {   // govde: {ad, r} json, satir sonu, gzip
  if (+(q.headers.get('content-length') || 0) > SINIR) return yaz(b, { hata: 'Bu seçenek kaydedilemeyecek kadar büyük.' }, 413);
  const v = Buffer.from(await q.arrayBuffer()), i = v.indexOf(10), g = v.subarray(i + 1); let k; try { k = JSON.parse(v.subarray(0, i).toString()); } catch { }
  const ad = typeof k?.ad === 'string' ? k.ad.trim().slice(0, 60) : '', r = typeof k?.r === 'string' && k.r.length < 120_000 && /^data:image\/jpeg;base64,[\w+/=]+$/.test(k.r) ? k.r : ''; if (i < 0 || !ad || g[0] !== 0x1f || g[1] !== 0x8b || v.length > SINIR) return yaz(b, { hata: 'olmaz' }, 400);
  if ((await oku()).length >= EN) return yaz(b, { hata: 'Çok fazla seçenek var, önce birkaçını sil.' }, 409);
  const id = crypto.randomUUID(); await put(`ortak/${id}.gz`, g, { ...O, contentType: 'application/octet-stream' }); return yaz(b, await degis(l => [...l, { id, ad, r, t: Date.now() }]));
});
export const DELETE = sar(async (q, b, a) => { const id = a.get('id'); return ID.test(id || '') ? yaz(b, await degis(l => l.filter(s => s.id !== id))) : yaz(b, { hata: 'olmaz' }, 400); });   // govde durur: yanlislikla silinen geri konabilir
