// Kapi paneli: model, renk, kasa, kol, ac/kapat ve "fotograftan kapi". Cizim kapi.js, fotograf kapifoto.js
import { MODEL, RENK, KOLT, KOLR, kapiResim } from './kapi.js';
import { fotoAc, fotoOku, desenYap, duzlestir } from './kapifoto.js';

/** E: { S, KAPI, panel, el, yol, gecmisEkle, kaydet, prob, bak, sec, eskiBoya, taban, enYakin } */
export function kapiPanelKur(E) {
  const { S, KAPI, el, yol } = E, D = () => S.durum.kapi, K = () => S.ev.kapilar; let kapsam = 'bu', no = 0, simdi = null;
  // fotograftan gelen kapilar bu cihazda kalir; kullanilanlar duzenle birlikte de kaydedilir
  let benim = []; try { const k = JSON.parse(localStorage.getItem('ev3d-kapilar')) || {}; for (const [id, t] of Object.entries(k)) { KAPI.tanimlar[id] = t; benim.push(id); } } catch { }
  const benimYaz = () => { try { localStorage.setItem('ev3d-kapilar', JSON.stringify(Object.fromEntries(benim.map(i => [i, KAPI.tanimlar[i]])))); return true; } catch { return false; } };
  const ad = id => (S.ev.odalar[K()[id].oda[1]]?.ad || id) + ' kapısı', ahsap = () => S.kat.malzeme.filter(m => m.d && m.grup === 'Kapak' && m.sinif.includes('dolap')), hedef = id => kapsam === 'ev' ? [id, ...Object.keys(K()).filter(k => k !== id)] : [id];
  const resim = {}, kuyruk = [], ciz = () => { const q = kuyruk.shift(); if (!q) return; try { q(); } catch (e) { console.warn(e); } setTimeout(ciz); };
  function resimYap(i, m) {   // kart resmi sirayla cizilir, panel beklemez
    const t = KAPI.tanimlar[m], yaz = () => { i.style.background = `#cfccc5 url(${resim[m]}) center/contain no-repeat`; }; if (resim[m]) return yaz(); if (t?.foto) { resim[m] = t.foto; return yaz(); }
    kuyruk.push(() => { const w = t ? t.g : 760, h = t ? t.y : 1960; resim[m] ||= kapiResim(t ? KAPI.desen(m, w, h) : MODEL.find(q => q.id === m).f(w, h), w, h, { c: t?.c || '#f1f0ec' }); yaz(); }); if (kuyruk.length === 1) setTimeout(ciz);
  }
  async function uyg(id, f) {   // f: durumu degistirir; butun kapilar secildiyse hepsi ayni olur
    E.gecmisEkle(); const y = f({ ...(D()[id] || {}) }); for (const k of hedef(id)) { if (!y) delete D()[k]; else D()[k] = { ...y, ...(k !== id ? D()[k]?.a ? { a: 1 } : { a: undefined } : {}) }; if (!D()[k]?.a) D()[k] && delete D()[k].a; KAPI.koy(k); if (k === id) { ac(id); } if (kapsam === 'ev') await new Promise(requestAnimationFrame); } E.kaydet(); E.prob();
  }
  const dug = (t, on, f) => el('button', { type: 'button', className: on ? 'on' : '', textContent: t, onclick: f });
  function ac(id, not, uy) {
    const ic = document.querySelector('#panel .ic'), y = simdi === id ? ic.scrollTop : 0, d = D()[id], yeni = !!d && KAPI.var_(d.m), t = yeni && KAPI.tanimlar[d.m]; simdi = id; no++;
    const kart = (m, ad_, sil) => { const i = el('i'), b = el('button', { className: 'kart' + ((yeni ? d.m : 'eski') === m ? ' on' : ''), onclick: () => modelSec(id, m) }, i, el('span', { textContent: ad_ })); if (m === 'eski') i.className = 'eskikapi'; else resimYap(i, m); return sil ? el('div', { className: 'kartk' }, b, el('button', { className: 'silk', textContent: '×', title: 'Sil', ariaLabel: `${ad_}: sil`, onclick: () => { benim = benim.filter(k => k !== m); benimYaz(); ac(id); } })) : b; };
    const renkler = (v, sec, bas = []) => el('div', { className: 'renkler' }, ...bas, ...[...ahsap(), ...RENK].map(m => el('button', { type: 'button', className: v?.id === m.id ? 'on' : '', title: m.ad, ariaLabel: m.ad, style: m.d ? `background:url(${yol(m.d)}) center/160%` : `background:${m.c}`, onclick: () => sec(m) }))), kendi = (v, sec) => el('div', { className: 'sat' }, el('label', {}, 'Kendi rengin', el('input', { type: 'color', value: v?.c || '#f1f0ec', onchange: e => sec({ id: 'renk' + e.target.value, ad: 'Boya', c: e.target.value, r: .42 }) })));
    const katalog = (v, sec) => { const l = S.kat.malzeme.filter(m => m.marka && m.sinif.includes('kapi')), g = {}; if (!l.length) return ''; l.forEach(m => (g[m.grup] ||= []).push(m));   /* gercek katalog renkleri (data/katalog_kaynak.json) */
      return el('details', { open: l.some(m => m.id === v?.id) }, el('summary', { textContent: `Katalog renkleri: ${Object.keys(g).join(', ')} (${l.length})` }), el('p', { className: 'not', textContent: 'Resmi kataloglardaki ad ve kodlar. Ekrandaki renk yaklaşıktır, almadan önce gerçek numuneye bakın.' }),
        ...Object.entries(g).flatMap(([a, q]) => [el('h3', { textContent: a }), el('div', { className: 'izg renk' }, ...q.map(m => el('button', { type: 'button', className: 'kart' + (v?.id === m.id ? ' on' : ''), title: [m.marka, m.ad, m.alt].filter(Boolean).join(' · '), onclick: () => sec(m) }, el('i', { style: m.d ? `background:url(${yol(m.d)}) center/160%;background-color:${m.c};background-blend-mode:multiply` : `background:${m.c}` }), el('span', { textContent: m.ad }), m.alt ? el('small', { textContent: m.alt }) : '')))])); };
    const foto = [...new Set([...benim, ...Object.values(D()).map(q => q.m).filter(m => KAPI.tanimlar[m])])], rs = r => uyg(id, q => ({ ...q, r })), ks = kr => uyg(id, q => { const { kr: _, ...z } = q; return kr ? { ...z, kr } : z; });
    E.panel(ad(id), [
      el('div', { className: 'sat', style: 'margin-top:0' }, el('button', { className: 'ana', textContent: 'Fotoğraftan kapı ekle', onclick: () => fotoPanel(id) })), not && el('p', { style: 'margin-top:10px', textContent: not }), uy && el('p', { className: 'uyari', textContent: uy }),
      el('div', { className: 'sekme' }, dug('Sadece bu', kapsam === 'bu', () => { kapsam = 'bu'; ac(id); }), dug('Bütün iç kapılar', kapsam === 'ev', () => { kapsam = 'ev'; ac(id); })),
      yeni && el('div', { className: 'sat', style: 'margin:0 0 12px' }, el('button', { textContent: d.a ? 'Kapıyı aç' : 'Kapıyı kapat', onclick: () => { E.gecmisEkle(); for (const k of hedef(id)) if (D()[k]) { d.a && k === id || D()[k].a && d.a ? delete D()[k].a : D()[k].a = 1; } const a = D()[id].a; for (const k of hedef(id)) if (D()[k]) { if (a) D()[k].a = 1; else delete D()[k].a; KAPI.koy(k); } E.kaydet(); ac(id); E.prob(); } })),
      ...(foto.length ? [el('h3', { textContent: 'Senin eklediklerin' }), el('div', { className: 'izg kapilar' }, ...foto.map(m => kart(m, KAPI.tanimlar[m].ad, benim.includes(m))))] : []),
      el('h3', { textContent: 'Kapı modeli' }), el('div', { className: 'izg kapilar' }, kart('eski', 'Şimdiki kapı'), ...MODEL.map(m => kart(m.id, m.ad))),
      ...(!yeni ? [el('div', { className: 'sat' }, el('button', { textContent: 'Şimdiki kapıyı boya', onclick: () => E.eskiBoya(id) }))] : [
        ...(t?.foto ? [] : [el('h3', { textContent: 'Kapı rengi' }), renkler(d.r || RENK[0], rs), katalog(d.r, rs), kendi(d.r, rs)]),
        el('h3', { textContent: 'Kasa ve pervaz rengi' }), t?.foto ? '' : el('div', { className: 'sekme', style: 'margin-top:0' }, dug('Kapıyla aynı', !d.kr, () => ks(null))), renkler(d.kr || t?.foto && RENK[0], ks), katalog(d.kr, ks), kendi(d.kr, ks),
        el('h3', { textContent: 'Kapı kolu' }), el('div', { className: 'sekme', style: 'margin-top:0' }, ...[...(t?.foto ? [['yok', 'Fotoğraftaki']] : []), ...KOLT].map(([k, a]) => dug(a, (d.kt || 'yuvarlak') === k, () => uyg(id, q => ({ ...q, kt: k }))))), d.kt === 'yok' ? '' : el('div', { className: 'sekme' }, ...Object.entries(KOLR).map(([k, [a]]) => dug(a, (d.kc || 'krom') === k, () => uyg(id, q => ({ ...q, kc: k }))))),
        el('div', { className: 'sat' }, el('button', { textContent: 'İlk haline döndür', onclick: () => uyg(id, () => null) }))])]);
    document.querySelector('#panel .ic').scrollTop = y;
  }
  function modelSec(id, m) {
    if (m === 'eski') return D()[id] || kapsam === 'ev' ? uyg(id, () => null) : null; const t = KAPI.tanimlar[m];
    return uyg(id, q => { const e = KAPI.tanimlar[q.m], y = { ...q, m, ...(KAPI.var_(q.m) ? {} : { a: 1 }) };   /* acik kapinin deseni yandan gorunmez: ilk secimde kapanir */ if (t && !t.foto) Object.assign(y, bicim(t)); else if (t) Object.assign(y, { kt: 'yok' }); else if (e?.foto) delete y.kt; if (t?.foto || e?.foto) delete y.r; return y; });
  }
  const bicim = t => { const a = ahsap(), w = t.ahsap === 'acik' ? a.find(m => /açık/i.test(m.ad)) || a.at(-1) : t.ahsap === 'orta' || t.ahsap === 'koyu' ? a.find(m => /ceviz/i.test(m.ad)) || a[0] : null, b = c => ({ id: 'renk' + c, ad: 'Boya', c, r: .42 }), r = w || b(t.c), y = { r, kt: t.kol?.kt || 'yuvarlak', kc: t.kol?.kc || 'krom' }; y.kr = t.kc && fark(t.kc, t.c) > 26 ? b(t.kc) : undefined; return y; }, fark = (a, b) => Math.max(...[1, 3, 5].map(i => Math.abs(parseInt(a.slice(i, i + 2), 16) - parseInt(b.slice(i, i + 2), 16))));
  // ---- fotograftan
  function tak(id, t, not) { const m = 'f' + Date.now().toString(36); KAPI.tanimlar[m] = t; benim.unshift(m); const kal = benimYaz(); D()[id] = { ...(D()[id] || {}) }; return modelSec(id, m).then(() => { D()[id].a = 1; KAPI.koy(id); E.kaydet(); E.bak(id); ac(id, not, kal ? '' : 'Bu cihazda yer kalmadı: bu kapı yalnız şimdiki düzende duruyor.'); }); }
  function fotoPanel(id, uyari) {
    simdi = null; no++; const d = el('input', { type: 'file', accept: 'image/*', hidden: true, onchange: () => d.files[0] && foto(id, d.files[0]) });
    E.panel('Fotoğraftan kapı', [el('p', { textContent: 'Beğendiğin kapının fotoğrafını ya da ekran görüntüsünü seç. Kapı önden ve bütün görünsün. Deseni, rengi ve kolu okunup evde çizilir.' }), uyari && el('p', { className: 'uyari', textContent: uyari }), d, el('div', { className: 'sat' }, el('button', { className: 'ana', textContent: 'Fotoğraf seç', onclick: () => d.click() })), el('p', { style: 'margin-top:12px', textContent: 'Resmi kopyaladıysan burada yapıştırman da yeter.' }), el('div', { className: 'sat' }, el('button', { textContent: 'Geri', onclick: () => ac(id) }))]); fotoPanel.id = id;
  }
  async function foto(id, blob) {
    let f; try { f = await fotoAc(blob); } catch { return fotoPanel(id, 'Bu resim açılamadı, başka bir resim seç.'); } const s = ++no, on = f.c.toDataURL('image/jpeg', .7), bitti = () => s !== no || document.querySelector('#panel').hidden; simdi = null;
    if (E.taban == null) return kose(id, f, 'Kendiliğinden okuma bu kopyada yok. Köşeleri göster, fotoğraf kapıya kaplansın.');
    E.panel('Fotoğraftan kapı', [el('div', { className: 'buyuk', style: `height:300px;background-image:url(${on})` }), el('p', { className: 'bekle', textContent: 'Kapının desenini okuyorum, yarım dakika kadar sürebilir…' })]); let r;
    try { r = await fotoOku(f, E.taban); } catch (e) { if (!bitti()) kose(id, f, e.message + ' Köşeleri sen göster, fotoğraf kapıya kaplansın.'); return; }
    if (bitti()) return; if (!r.kapi) return fotoPanel(id, r.sorun || 'Bu resimde kapı bulamadım.'); const t = desenYap(r); if (!t) return kose(id, f, 'Deseni okuyamadım. Köşeleri sen göster, fotoğraf kapıya kaplansın.');
    son = { f, r }; await tak(id, t, 'Fotoğraftan çizdim. Ölçüsü bu evin kapısına göre; deseni tam tutmadıysa başka bir fotoğrafla dene.');
  }
  let son = null;
  function kose(id, f, not) {   // dort kose elle: noktalar suruklenir
    const s = ++no, N = 'http://www.w3.org/2000/svg', sv = document.createElementNS(N, 'svg'), cg = document.createElementNS(N, 'polygon'), P = [[.2, .08], [.8, .08], [.8, .94], [.2, .94]].map(([a, b]) => [a * f.w, b * f.h]), r = Math.max(f.w, f.h) / 34; let ters = false, tut = -1; simdi = null;
    sv.setAttribute('viewBox', `0 0 ${f.w} ${f.h}`); sv.setAttribute('class', 'kose'); sv.style.backgroundImage = `url(${f.c.toDataURL('image/jpeg', .8)})`; const nk = P.map(() => { const c = document.createElementNS(N, 'circle'); c.setAttribute('r', r); return c; }), yaz = () => { cg.setAttribute('points', P.map(p => p.join()).join(' ')); nk.forEach((c, i) => { c.setAttribute('cx', P[i][0]); c.setAttribute('cy', P[i][1]); }); }; sv.append(cg, ...nk); yaz();
    const yer = e => { const b = sv.getBoundingClientRect(); return [(e.clientX - b.left) / b.width * f.w, (e.clientY - b.top) / b.height * f.h]; };
    sv.onpointerdown = e => { const q = yer(e); tut = P.map((p, i) => [Math.hypot(p[0] - q[0], p[1] - q[1]), i]).sort((a, b) => a[0] - b[0])[0][1]; sv.setPointerCapture(e.pointerId); }; sv.onpointermove = e => { if (tut < 0) return; const q = yer(e); P[tut] = [Math.max(0, Math.min(f.w, q[0])), Math.max(0, Math.min(f.h, q[1]))]; yaz(); }; sv.onpointerup = sv.onpointercancel = () => tut = -1;
    const kl = el('div', { className: 'sekme', style: 'margin-top:0' }), klc = () => kl.replaceChildren(dug('Kol solda', ters, () => { ters = true; klc(); }), dug('Kol sağda', !ters, () => { ters = false; klc(); })); klc();
    E.panel('Fotoğraftan kapı', [not && el('p', { className: 'uyari', textContent: not }), el('p', { textContent: 'Dört noktayı kapının köşelerine sürükle (kasayı alma).' }), sv, el('h3', { textContent: 'Fotoğrafta kol nerede?' }), kl, el('div', { className: 'sat dip' }, el('button', { textContent: 'Geri', onclick: () => ac(id) }), el('button', { className: 'ana', textContent: 'Kapıya kapla', onclick: () => { if (s === no) tak(id, duzlestir(f, P, ters), 'Fotoğraf kapıya kaplandı; kabartması düz görünür.'); } }))]);
  }
  addEventListener('paste', e => { const h = document.querySelector('#panel h2')?.textContent, id = simdi || (h === 'Fotoğraftan kapı' ? fotoPanel.id : null), b = [...(e.clipboardData?.files || [])].find(q => q.type.startsWith('image/')); if (b && id && !document.querySelector('#panel').hidden && (simdi ? h === ad(simdi) : true)) { e.preventDefault(); foto(id, b); } });
  return { enYakin: E.enYakin, ac: id => { simdi = null; ac(id); }, foto, fotoPanel, get son() { return son; }, onune: (id = E.enYakin()) => { E.bak(id); simdi = null; ac(id); }, onuneFoto: (id = E.enYakin()) => { E.bak(id); fotoPanel(id); } };
}
