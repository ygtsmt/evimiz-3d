// Priz ve anahtarlar (yeni hal): kodla cizilir. Yer ev.json 'prizler' [{ad, tip: priz|anahtar|tv|data|kor, oda, p: [x, y, z] duvar yuzu, n: [nx, ny] odaya dogru}].
// Gorunum katalog.json 'priz' [{id, marka, seri, cerceve: kare|yuvarlak|ince, renkler: [{id, ad, kod, c}]}]. Isik eklenen esya gibi: odanin yansima kupu (golgeli, yuzey yonune gore).
// Kayit: S.durum.priz = {s: seri, r: renk} (butun ev), S.durum.prizTek = {ad: {s, r}} (tek tek).
import * as THREE from 'three';

const MM = .001, V2 = THREE.Vector2;
const BICIM = { kare: { r: 3, d: 8, b: .8 }, yuvarlak: { r: 14, d: 9.5, b: 2.6 }, ince: { r: 2.5, d: 4.5, b: .5 } };   // cerceve kose yaricapi, kalinlik, pah (mm)
const kutu = (w, h, r, d, b) => { const s = new THREE.Shape(), x = -w / 2, y = -h / 2; r = Math.min(r, w / 2 - .1, h / 2 - .1);
  s.moveTo(x + r, y); s.lineTo(x + w - r, y); s.quadraticCurveTo(x + w, y, x + w, y + r); s.lineTo(x + w, y + h - r); s.quadraticCurveTo(x + w, y + h, x + w - r, y + h); s.lineTo(x + r, y + h); s.quadraticCurveTo(x, y + h, x, y + h - r); s.lineTo(x, y + r); s.quadraticCurveTo(x, y, x + r, y);
  const g = new THREE.ExtrudeGeometry(s, { depth: Math.max(.1, d - 2 * b) * MM, bevelEnabled: b > 0, bevelThickness: b * MM, bevelSize: b * MM, bevelSegments: 3, curveSegments: 10 }); g.scale(MM, MM, 1); g.translate(0, 0, b * MM); return g; };
const silindir = (r, h, z, ac = false) => new THREE.CylinderGeometry(r * MM, r * MM, h * MM, 48, 1, ac).rotateX(Math.PI / 2).translate(0, 0, z * MM + h * MM / 2);

/** E: { S, B, sahne, malzeme, yamaE, isikUygula } */
export function prizKur(E) {
  const { S } = E, grup = new THREE.Group(), cihaz = []; E.sahne.add(grup); S.durum.priz = null; S.durum.prizTek = {};
  const L = () => S.ev.prizler || [], seriler = () => S.kat.priz || [];
  const seriBul = id => seriler().find(q => q.id === id) || seriler()[0], secim = ad => { const d = S.durum.prizTek[ad] || S.durum.priz || {}; const s = seriBul(d.s); return { s, r: s?.renkler.find(q => q.id === d.r) || s?.renkler[0] }; };
  function parca(G, mal, q, oda) {
    const m = new THREE.Mesh(G, mal); m.userData = { b: { birim: 'Priz_' + q.ad, oda, tur: 'priz', lm: '' }, asil: 'priz', anahtar: 'Priz_' + q.ad + '|priz', priz: q.ad }; m.receiveShadow = true; return m;
  }
  function ciz(q) {
    const { s, r } = secim(q.ad); if (!s || !r) return; const bc = BICIM[s.cerceve] || BICIM.kare, oda = q.oda;
    const mal = t => { const m = E.malzeme('priz', t, true); m.envMap = S.prob[oda] || S.prob.hol || null; E.yamaE(m, S.ev.odalar[oda]?.ek?.[S.isik] ?? 1.2); return m; };
    const renk = mal({ c: r.c, r: /metal|gümüş|alüminyum|krom|çelik|inox|gold|dore|bronz|titanyum/i.test(r.ad) ? .3 : .38, m: /metal|gümüş|alüminyum|krom|çelik|inox|gold|dore|bronz|titanyum/i.test(r.ad) ? .55 : 0 }),
      koyu = mal({ c: '#161617', r: .7 }), metal = mal({ c: '#c9c9c6', r: .25, m: .9 }), ic = mal({ c: new THREE.Color(r.c).multiplyScalar(.72).getStyle(), r: .5 });
    const k = new THREE.Group(), n = new THREE.Vector3(q.n[0], 0, -q.n[1]); k.position.copy(E.B(q.p[0], q.p[1], q.p[2])).addScaledVector(n, .0004); k.quaternion.setFromUnitVectors(new THREE.Vector3(0, 0, 1), n);
    const ekle = (g, m) => { const o = parca(g, m, q, oda); k.add(o); return o; };
    ekle(kutu(86, 86, bc.r, bc.d, bc.b), renk);                     // cerceve
    let ust = bc.d;
    if (s.cerceve === 'ince') { ekle(kutu(56, 56, 3, 4, .6).translate(0, 0, bc.d * MM), renk); ust += 4; }   // ince cercevede one cikan mekanizma
    const Z = ust;
    const modul = (w = 50) => { ekle(kutu(w + 1.6, w + 1.6, Math.min(bc.r, 5), .5, 0).translate(0, 0, Z * MM - .0003), koyu); ekle(kutu(w, w, Math.min(bc.r, 4.5), 1.6, .5).translate(0, 0, Z * MM), renk); };   /* mekanizma: ince koyu aralikli ic kare */
    const Y = Z + 1.6;
    if (q.tip === 'priz') {                                          // topraklı (schuko): yuvarlak cukur, iki delik, iki topraklama yayi
      modul(); const icd = mal({ c: new THREE.Color(r.c).multiplyScalar(.8).getStyle(), r: .45 }); icd.side = THREE.BackSide; const H = 5.5;   /* one cikik yuvarlak yaka, ici yaka dibinde */
      ekle(silindir(23.5, H, Y, true), renk); ekle(new THREE.RingGeometry(19 * MM, 23.5 * MM, 48).translate(0, 0, (Y + H) * MM), renk); ekle(silindir(19, H, Y, true), icd);
      ekle(new THREE.CircleGeometry(19 * MM, 48).translate(0, 0, (Y + .3) * MM), ic);
      for (const x of [-9.5, 9.5]) { ekle(new THREE.CircleGeometry(3.4 * MM, 24).translate(x * MM, 0, (Y + .35) * MM), mal({ c: new THREE.Color(r.c).multiplyScalar(.6).getStyle(), r: .5 })); ekle(new THREE.CircleGeometry(2.4 * MM, 24).translate(x * MM, 0, (Y + .4) * MM), koyu); }
      for (const y of [-17.6, 17.6]) ekle(new THREE.BoxGeometry(7 * MM, 2.2 * MM, 3.8 * MM).translate(0, y * MM, (Y + .3 + 1.9) * MM), metal);
    } else if (q.tip === 'anahtar') {                                // klavye: ince koyu aralik, hafif egik tus, ortada ince cizgi
      ekle(kutu(56, 56, Math.min(bc.r, 6), .6, 0).translate(0, 0, Z * MM - .0002), koyu);
      const t = kutu(54, 54, Math.min(bc.r, 5.5), 3.2, .8); t.rotateX(-1.6 * Math.PI / 180); t.translate(0, 0, Z * MM); ekle(t, renk);
      ekle(new THREE.BoxGeometry(8 * MM, 1.2 * MM, .3 * MM).translate(0, -18 * MM, (Z + 3.4) * MM), ic);
    } else if (q.tip === 'tv') {                                     // anten + uydu: iki metal soket
      modul();
      for (const x of [-10, 10]) { ekle(silindir(7, 2, Y).translate(x * MM, 0, 0), renk); ekle(silindir(4.6, 6, Y + 2).translate(x * MM, 0, 0), metal); ekle(silindir(3.2, .5, Y + 7.8).translate(x * MM, 0, 0), koyu); ekle(silindir(.8, 1.5, Y + 7).translate(x * MM, 0, 0), metal); }
    } else if (q.tip === 'data') {                                   // RJ45: koseli yuva + kapakcik
      modul(); ekle(kutu(22, 20, 2, 2, .4).translate(0, 0, Y * MM), renk); ekle(new THREE.BoxGeometry(12 * MM, 10 * MM, .6 * MM).translate(0, -1 * MM, (Y + 1.8) * MM), koyu); ekle(new THREE.BoxGeometry(5 * MM, 2.4 * MM, .7 * MM).translate(0, -6.5 * MM, (Y + 1.8) * MM), koyu);
    } else modul();                                                  // kor kapak
    // duvara dusen yumusak golge
    const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), gr = x.createRadialGradient(32, 32, 18, 32, 32, 31); gr.addColorStop(0, 'rgba(0,0,0,.30)'); gr.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = gr; x.fillRect(0, 0, 64, 64);
    const g = new THREE.Mesh(new THREE.PlaneGeometry(.104, .104), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); g.position.set(.0015, -.003, .0002); g.raycast = () => { }; k.add(g);
    grup.add(k); cihaz.push(k); for (const o of k.children) if (o.userData.priz) S.yuzey.push(o);
  }
  function temizle() { for (const k of cihaz) { grup.remove(k); for (const o of k.children) { const i = S.yuzey.indexOf(o); if (i >= 0) S.yuzey.splice(i, 1); o.geometry.dispose(); o.material.map?.dispose(); o.material.dispose(); } } cihaz.length = 0; }
  const gorunur = v => { grup.visible = !!v; for (const k of cihaz) for (const o of k.children) o.visible = !!v; };
  function kur() { temizle(); for (const q of L()) ciz(q); gorunur(S.durum.yeni); E.isikUygula(); }
  return {
    grup, kur, secim, seriler, BICIM,
    gorunur,
    durum: () => ({ ...(S.durum.priz ? { priz: S.durum.priz } : {}), ...(Object.keys(S.durum.prizTek).length ? { prizTek: S.durum.prizTek } : {}) }),
    durumKur: d => { const a = JSON.stringify([S.durum.priz, S.durum.prizTek]); S.durum.priz = d.priz || null; S.durum.prizTek = { ...(d.prizTek || {}) }; if (a !== JSON.stringify([S.durum.priz, S.durum.prizTek]) || !cihaz.length) kur(); },
  };
}
