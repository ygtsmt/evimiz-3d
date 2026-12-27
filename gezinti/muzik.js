// Arka plan muzigi: TikTok'un resmi gomulu oynaticisi (developers.tiktok.com/doc/embed-player). Dosya indirilmez, internet ister.
// Oynatici sessiz baslatilir (baslamadan komut dinlemiyor), sayfaya ilk dokunusta sesi acilir: tarayicilar dokunmadan ses caldirmaz.
const K = 'https://www.tiktok.com', A = 'ev3d-ses';
export function muzikKur(m, dugme) {
  if (!m?.tiktok) return; dugme.hidden = false;
  let istek = true, dokundu = false, hazir = false, hal = -1, sesli = false, f, kart, sayac; try { istek = localStorage.getItem(A) !== '0'; } catch { }
  const de = (type, value) => f?.contentWindow?.postMessage({ type, value, 'x-tiktok-player': true }, K), acik = () => istek && dokundu && !document.hidden, calar = () => hal === 1 && sesli;
  const goster = v => kart?.classList.toggle('gor', v), yaz = () => { dugme.textContent = !istek || !dokundu ? 'Sesi aç' : calar() || document.hidden ? 'Sesi kapat' : 'Müzik açılıyor…'; };
  const sil = () => { kart?.remove(); f = kart = null; hazir = sesli = false; hal = -1; };
  const kur = () => {
    kart = document.createElement('div'); kart.id = 'muzik'; const p = document.createElement('p'), x = document.createElement('button'); p.textContent = 'Müzik kendi başlayamadı. Aşağıdan bir kere oynat.'; x.textContent = '×'; x.setAttribute('aria-label', 'Müziği kapat'); x.onclick = () => degis(false);
    f = document.createElement('iframe'); f.title = 'Müzik'; f.allow = 'autoplay; encrypted-media'; f.src = `${K}/player/v1/${encodeURIComponent(m.tiktok)}?autoplay=1&muted=1&loop=1&rel=0`; kart.append(p, x, f); document.body.append(kart);
  };
  // bekle: hazir olup baslamayan oynatici gosterilir (tarayici engeli); hic acilmayan birakilir, dugmeye basinca yeniden denenir
  const bekle = () => { clearTimeout(sayac); if (!acik() || calar()) return; sayac = setTimeout(() => { if (!acik() || calar()) return; if (hazir) { if (hal !== 3) goster(true); bekle(); } else { sil(); istek = false; dugme.title = 'Müzik açılamadı, internetine bakıp yeniden dene'; yaz(); } }, hazir ? 9000 : 40000); };
  const uygula = () => { if (istek && !f) kur(); if (hazir) { if (acik()) { de('unMute'); de('play'); } else if (dokundu || !istek || document.hidden) de('pause'); } if (!istek) goster(false); bekle(); yaz(); };
  const degis = v => { istek = v; dokundu = true; dugme.title = m.ad || ''; try { localStorage.setItem(A, v ? '1' : '0'); } catch { } uygula(); };
  addEventListener('message', e => {
    if (e.origin !== K || !f || e.source !== f.contentWindow || !e.data?.['x-tiktok-player']) return; const { type: t, value: v } = e.data;
    if (t === 'onPlayerReady') { hazir = true; return uygula(); } if (t === 'onStateChange') { hal = v; if (v === 1 && dokundu && !acik()) de('pause'); if (v === 0 && acik()) { de('seekTo', 0); de('play'); } } else if (t === 'onMute') sesli = !v; else return;
    if (hal === 1 && !sesli && acik()) de('unMute'); if (calar()) { goster(false); clearTimeout(sayac); } yaz();
  });
  const ilk = e => { for (const t of ['pointerup', 'keydown']) removeEventListener(t, ilk, true); if (dokundu || dugme.contains(e.target)) return; dokundu = true; uygula(); };
  for (const t of ['pointerup', 'keydown']) addEventListener(t, ilk, true); document.addEventListener('visibilitychange', uygula);
  dugme.title = m.ad || ''; dugme.onclick = () => degis(!(istek && dokundu)); uygula(); return { durum: () => ({ istek, dokundu, hazir, hal, sesli, kart: kart?.className }) };
}
