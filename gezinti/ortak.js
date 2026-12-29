// Kaydedilen secenekleri baska cihazlarla paylasir (sunucusu yayin/api/ortak.js). Secenekteki kendi esyalarin da birlikte gider.
const HATA = 'Ortak kayıtlara ulaşamadım. İnternetine bakıp yeniden dene.', EN = 4_100_000;
const b64 = b => new Promise((c, r) => { const f = new FileReader(); f.onload = () => c(f.result.slice(f.result.indexOf(',') + 1)); f.onerror = () => r(f.error); f.readAsDataURL(new Blob([b])); });
const coz = async s => (await fetch('data:application/octet-stream;base64,' + s)).arrayBuffer();
export function ortakKur(taban) {
  const U = taban + 'api/ortak', eski = new Map(), iste = async (q, o) => { let r; try { r = await fetch(U + q, { signal: AbortSignal.timeout(45000), ...o }); } catch { throw Error(HATA); } if (!r.ok) throw Error((await r.json().catch(() => ({}))).hata || HATA); return r; };
  const temiz = l => l.filter(s => s && typeof s.ad === 'string' && /^[\w-]+$/.test(s.id)).map(s => ({ ...s, r: /^data:image\/jpeg;base64,[\w+/=]+$/.test(s.r) ? s.r : '' })).reverse();   // en yeni basta
  // sigmazsa once duzenleme fotografi, sonra magazanin 3D modeli birakilir (esya yine olcusunde durur)
  const paketle = async (d, urunler) => { for (const at of [[], ['tam'], ['tam', 'glb']]) { const u = await Promise.all(urunler.map(async r => { const q = { ...r }; delete q.glbVeri; delete q.tripoVeri; delete q.tripoQ; delete q.tripoM; delete q.eski; delete q.silik; delete q.eskiT; for (const k of at) if (k !== 'tam' || q.foto || q.resim) delete q[k]; if (q.glb) q.glb = await b64(q.glb); return q; })), g = await new Response(new Blob([JSON.stringify({ d, urunler: u })]).stream().pipeThrough(new CompressionStream('gzip'))).blob(); if (g.size < EN) return g; } throw Error('Bu seçenek paylaşılamayacak kadar büyük. Fotoğraflı birkaç eşyayı kaldırıp yeniden dene.'); };
  return {
    liste: async () => temiz(await (await iste('')).json()),
    kaydet: async (ad, r, d, urunler) => temiz(await (await iste('', { method: 'POST', headers: { 'Content-Type': 'application/octet-stream' }, body: new Blob([JSON.stringify({ ad, r }), '\n', await paketle(d, urunler)]) })).json()),
    sil: async id => temiz(await (await iste('?id=' + id, { method: 'DELETE' })).json()),
    ac: async id => { if (!eski.has(id)) { const q = JSON.parse(await new Response((await iste('?id=' + id)).body.pipeThrough(new DecompressionStream('gzip'))).text()); for (const r of q.urunler) if (r.glb) r.glb = await coz(r.glb); eski.set(id, q); } return eski.get(id); },
  };
}
