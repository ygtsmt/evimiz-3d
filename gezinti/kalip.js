// Hazir modeli olmayan turler icin koddan cizilen sade modeller. Olcu metre, tam urunun olcusu; on yuz +z, taban y=0.
// Her parcanin malzeme adi parca adidir; renk ve malzemeyi uygulama.js verir. UV metre: dokular gercek boyunda durur.
import * as THREE from 'three';
const V = (...a) => new THREE.Vector3(...a), M = {}, mal = ad => M[ad] ||= new THREE.MeshBasicMaterial({ name: ad });
const say = Math.max, az = Math.min, kis = (v, a, b) => say(a, az(b, v));

// kutu izdusumu: her yuz kendi duzleminde metre cinsinden; dam: ahsap damarinin yonu (dokuda v)
function uv(g, dam = 'y') {
  const p = g.attributes.position, n = g.attributes.normal, o = new Float32Array(p.count * 2), k = { x: 0, y: 1, z: 2 }[dam];
  for (let i = 0; i < p.count; i++) { const P = [p.getX(i), p.getY(i), p.getZ(i)], N = [n.getX(i), n.getY(i), n.getZ(i)].map(Math.abs), e = N.indexOf(Math.max(...N)), d = [0, 1, 2].filter(q => q !== e), b = d.includes(k) ? k : d[1], a = d.find(q => q !== b); o[i * 2] = P[a]; o[i * 2 + 1] = P[b]; }
  g.setAttribute('uv', new THREE.BufferAttribute(o, 2)); return g;
}
// kenari yuvarlatilmis kutu; egri: noktayi tasiyan islev (minder kabarikligi, sirt kavisi)
function kutuG(w, h, d, r = .004, egri, dam) {
  r = az(r, w / 2, h / 2, d / 2); const k = 3, N = egri ? 14 : 1, S = 2 * k + N, g = new THREE.BoxGeometry(1, 1, 1, S, S, S), p = g.attributes.position, n = g.attributes.normal, y = [w / 2, h / 2, d / 2];
  const yer = (t, a) => { const i = Math.round((t + .5) * S), u = i <= k ? -a + r * i / k : i >= S - k ? a - r * (S - i) / k : -a + r + (2 * a - 2 * r) * (i - k) / N; return u; };
  for (let i = 0; i < p.count; i++) {
    const P = [p.getX(i), p.getY(i), p.getZ(i)].map((t, e) => yer(t, y[e])), I = P.map((v, e) => kis(v, -(y[e] - r), y[e] - r)), D = V(...P.map((v, e) => v - I[e])); let m = V(n.getX(i), n.getY(i), n.getZ(i)); if (D.lengthSq() > 1e-12) { m = D.clone().normalize(); P.forEach((_, e) => P[e] = I[e] + m.getComponent(e) * r); }
    let q = V(...P); if (egri) { const a = Math.abs(m.y) < .9 ? V(0, 1, 0) : V(1, 0, 0), t1 = a.cross(m).normalize(), t2 = m.clone().cross(t1), f = v => egri(v.clone()), e = 1e-4, o = f(q); m = f(q.clone().addScaledVector(t1, e)).sub(o).cross(f(q.clone().addScaledVector(t2, e)).sub(o)).normalize(); q = o; }
    p.setXYZ(i, q.x, q.y, q.z); n.setXYZ(i, m.x, m.y, m.z);
  }
  return uv(g, dam ?? (w > h * 1.3 ? 'x' : h > .3 ? 'y' : w > d ? 'x' : 'z'));
}
// ust uste halkalar: [y, yari en, yari derinlik, kose sertligi, z kaymasi]; oval, dikdortgen, D bicimi kaplar
function halkaG(L, { alt = 1, ust = 1, N = 72 } = {}) {
  const P = [], I = [], X = (c, n) => Math.sign(c) * Math.abs(c) ** (2 / n), hk = ([y, a, b, n = 2, z = 0]) => { for (let i = 0; i < N; i++) { const t = i / N * 2 * Math.PI, c = Math.cos(t), s = Math.sin(t), m = Array.isArray(n) ? n[s < 0 ? 0 : 1] : n; P.push(a * X(c, m), y, b * X(s, m) + z); } };
  L.forEach(hk); for (let j = 0; j < L.length - 1; j++) for (let i = 0; i < N; i++) { const a = j * N + i, b = j * N + (i + 1) % N; I.push(a, a + N, b, b, a + N, b + N); }
  const kap = (l, yon) => { hk(l); const o = P.length / 3; P.push(0, l[0], l[4] || 0); for (let i = 0; i < N; i++) yon ? I.push(o, o - N + (i + 1) % N, o - N + i) : I.push(o, o - N + i, o - N + (i + 1) % N); }; if (alt) kap(L[0], 0); if (ust) kap(L.at(-1), 1);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); return uv(g);
}
const akici = l => new THREE.SplineCurve(l.map(([r, y]) => new THREE.Vector2(r, y))).getPoints(l.length * 8).map(p => [say(0, p.x), p.y]);   // koseli kesit yerine akan kavis
const lathe = (l, N = 48) => uv(new THREE.LatheGeometry(l.map(([r, y]) => new THREE.Vector2(r, y)), N));
function sekilG(w, h, tip, f = 0, kal = .02) { // ayna bicimi; f: cerceve eni (verilirse halka)
  const ciz = (s, w, h, dy) => { const a = w / 2, b = h / 2; if (tip === 'yuvarlak') s.absellipse(0, 0, a, b, 0, 2 * Math.PI, false); else if (tip === 'kemer') { s.moveTo(-a, -b + dy); s.lineTo(a, -b + dy); s.lineTo(a, b - a); s.absarc(0, b - a, a, 0, Math.PI, false); s.lineTo(-a, -b + dy); } else { const r = az(.012, a / 3); s.moveTo(-a + r, -b); s.lineTo(a - r, -b); s.quadraticCurveTo(a, -b, a, -b + r); s.lineTo(a, b - r); s.quadraticCurveTo(a, b, a - r, b); s.lineTo(-a + r, b); s.quadraticCurveTo(-a, b, -a, b - r); s.lineTo(-a, -b + r); s.quadraticCurveTo(-a, -b, -a + r, -b); } return s; };
  if (!f) return uv(new THREE.ShapeGeometry(ciz(new THREE.Shape(), w, h, 0), 48)); const s = ciz(new THREE.Shape(), w, h, 0); s.holes.push(ciz(new THREE.Path(), w - 2 * f, h - 2 * f, 0)); return uv(new THREE.ExtrudeGeometry(s, { depth: kal, bevelEnabled: false, curveSegments: 48 }));
}
class Grup extends THREE.Group {
  p(ad, g, x = 0, y = 0, z = 0, rx = 0, ry = 0, rz = 0) { const m = new THREE.Mesh(g, mal(ad)); m.position.set(x, y, z); m.rotation.set(rx, ry, rz); this.add(m); return m; }
  kutu(ad, w, h, d, x, y, z, r, egri, dam) { return this.p(ad, kutuG(w, h, d, r, egri, dam), x, y + h / 2, z); }
  boru(ad, a, b, r, r2 = r) { const v = b.clone().sub(a), m = this.p(ad, uv(new THREE.CylinderGeometry(r2, r, v.length(), 20)), ...a.clone().add(b).multiplyScalar(.5)); m.quaternion.setFromUnitVectors(V(0, 1, 0), v.normalize()); return m; }
  disk(ad, r, h, x, y, z, r2 = r) { return this.p(ad, uv(new THREE.CylinderGeometry(r2, r, h, 40), 'x'), x, y + h / 2, z); }
}
const kabar = (w, d, k) => p => { const u = kis(p.x / w * 2, -1, 1), v = kis(p.z / d * 2, -1, 1); if (p.y > 0) p.y += k * ((1 - u ** 4) * (1 - v ** 4) - 1); return p; };

const CIZ = {
  kutu(g, W, D, H) { g.kutu('kapak', W, H, D, 0, 0, 0, .006, null, H > W ? 'y' : 'x'); },
  hali(g, W, D, H) { g.p('hali', uv(new THREE.CylinderGeometry(.5, .5, H, 96)), 0, H / 2, 0).scale.set(W, 1, D); const m = g.children[0]; m.geometry.applyMatrix4(new THREE.Matrix4().makeScale(W, 1, D)); m.scale.set(1, 1, 1); uv(m.geometry); },
  bank(g, W, D, H) { const s = az(.11, H * .3); g.kutu('kumas', W, s, D, 0, H - s, 0, .028, kabar(W, D, .012)); g.kutu('ahsap', W - .03, .03, D - .03, 0, H - s - .03, 0); for (const x of [-1, 1]) for (const z of [-1, 1]) g.boru('ayak', V(x * (W / 2 - .05), 0, z * (D / 2 - .05)), V(x * (W / 2 - .08), H - s - .03, z * (D / 2 - .08)), .011, .016); },
  ofis(g, W, D, H) {
    const hs = kis(H * .43, .4, .52), R = az(W, D) / 2 - .028, bas = H > 1.15, yb = H - (bas ? .2 : 0), kol = W > .56;
    for (let i = 0; i < 5; i++) { const a = i * 2 * Math.PI / 5 + Math.PI / 2, c = Math.cos(a), s = Math.sin(a); g.boru('ayak', V(c * .03, .1, s * .03), V(c * R, .066, s * R), .02, .013); g.p('siyahmetal', uv(new THREE.CylinderGeometry(.028, .028, .045, 20)), c * R, .028, s * R, Math.PI / 2, 0, a); }
    g.disk('ayak', .032, .07, 0, .06, 0); g.disk('siyahmetal', .025, hs - .17, 0, .12, 0); g.kutu('siyahmetal', .22, .035, .24, 0, hs - .075, 0, .01);
    g.kutu('kumas', W * (kol ? .78 : .96), .085, D * .72, 0, hs - .04, D * .06, .035, kabar(W * .78, D * .72, .014));
    const sw = W * (kol ? .74 : .9), sh = yb - hs - .1, kav = p => { p.z += (p.x / sw * 2) ** 2 * .05 - Math.sin(kis(p.y / sh + .5, 0, 1) * Math.PI) * -.02; return p; }; g.kutu('kumas', sw, sh, .06, 0, hs + .1, -D * .34, .026, kav).rotation.x = -.1;
    g.boru('siyahmetal', V(0, hs - .05, -D * .12), V(0, hs + .16, -D * .39), .018); if (bas) { g.kutu('kumas', W * .42, .15, .06, 0, H - .16, -D * .41, .028); g.boru('siyahmetal', V(0, yb - .04, -D * .42), V(0, H - .1, -D * .43), .01); }
    if (kol) for (const x of [-1, 1]) { g.boru('siyahmetal', V(x * W * .3, hs - .03, 0), V(x * (W / 2 - .035), hs + .02, 0), .012); g.boru('siyahmetal', V(x * (W / 2 - .035), hs + .02, 0), V(x * (W / 2 - .035), hs + .2, 0), .014); g.kutu('siyahmetal', .066, .028, D * .38, x * (W / 2 - .034), hs + .2, 0, .012); }
  },
  bar(g, W, D, H) {
    const sirt = H > .86, hs = sirt ? kis(H - .28, .62, .78) : H, s = .06; g.kutu('kumas', W * .94, s, D * .84, 0, hs - s, D * .05, .024, kabar(W * .94, D * .84, .01)); g.kutu('ahsap', W * .84, .016, D * .74, 0, hs - s - .016, D * .05, .006);
    const u = [[-1, 1], [1, 1], [1, -1], [-1, -1]].map(([x, z]) => [V(x * (W / 2 - .016), 0, z * (D / 2 - .016)), V(x * W * .33, hs - s - .012, z * D * .28 + D * .04)]), ara = u.map(([a, b]) => a.clone().lerp(b, .23 / (hs - s) + .02)); u.forEach(([a, b]) => g.boru('ayak', a, b, .011, .014)); ara.forEach((a, i) => g.boru('ayak', a, ara[(i + 1) % 4], .008));
    if (sirt) { const h = az(.24, H - hs - .02), w = W * .9; g.kutu('kumas', w, h, .045, 0, H - h, -D * .4, .02, p => { p.z += (p.x / w * 2) ** 2 * .06; return p; }); for (const x of [-1, 1]) g.boru('ayak', V(x * W * .3, hs - s, -D * .3), V(x * W * .3, H - h * .5, -D * .38), .009); }
  },
  makyaj(g, W, D, H) {
    const ay = H > .98, t = ay ? kis(H * .56, .72, .8) : H, dw = W > .95 ? az(.42, W * .4) : 0, c = .14; g.kutu('kapak', W, .024, D, 0, t - .024, 0, .003, null, 'x'); g.kutu('kapak', W - .02, c, D - .02, 0, t - .024 - c, -.004, .003, null, 'x');
    const on = (x, y, w, h) => { g.kutu('kapak', w - .006, h - .006, .016, x, y + .003, D / 2 - .008, .003, null, 'x'); g.kutu('ayak', .1, .01, .014, x, y + h - .03, D / 2 + .002 - .005, .003); }, sol = W - .02 - dw, n = sol > .7 ? 2 : 1; for (let i = 0; i < n; i++) on(-W / 2 + .01 + sol / n * (i + .5), t - .024 - c, sol / n, c);
    if (dw) { g.kutu('kapak', dw, t - .024 - c - .02, D - .02, W / 2 - .01 - dw / 2, .02, -.004, .003); const h = (t - .024 - .03) / 3; for (let i = 0; i < 3; i++) on(W / 2 - .01 - dw / 2, .03 + i * h, dw, h); }
    for (const x of dw ? [-1] : [-1, 1]) for (const z of [-1, 1]) g.boru('ayak', V(x * (W / 2 - .03), 0, z * (D / 2 - .035)), V(x * (W / 2 - .045), t - .024 - c, z * (D / 2 - .05)), .01, .015);
    if (ay) { const aw = W * .62, ah = H - t; g.p('kapak', sekilG(aw, ah, 'dik', .018, .022), 0, t + ah / 2, -D / 2 + .004); g.kutu('kapak', aw - .02, ah - .02, .008, 0, t + .01, -D / 2 + .006, .002); g.p('ayna', sekilG(aw - .034, ah - .034, 'dik'), 0, t + ah / 2, -D / 2 + .018); }
  },
  yuvarlakmasa(g, W, D, H) {
    const k = .032, L = lathe([[0, -k / 2], [.488, -k / 2], [.497, -k / 4], [.5, 0], [.499, k * .3], [.494, k / 2], [0, k / 2]].map(([a, b]) => [a, b]), 96), m = g.p('ahsap', L, 0, H - k / 2, 0); L.applyMatrix4(new THREE.Matrix4().makeScale(W, 1, D)); L.computeVertexNormals(); uv(L, 'x');
    if (H > .55) { const r = az(W, D) * .26; g.p('ayak', lathe([[0, 0], [r, 0], [r, .008], [r - .004, .012], [.06, .03], [.038, .06], [.032, .2], [.032, H - k - .05], [.06, H - k - .012], [.12, H - k], [0, H - k]], 64)); }
    else for (let i = 0; i < 3; i++) { const a = i * 2 * Math.PI / 3 + Math.PI / 2, c = Math.cos(a), s = Math.sin(a); g.boru('ayak', V(c * W * .44, 0, s * D * .44), V(c * W * .3, H - k, s * D * .3), .011, .017); }
  },
  raf(g, W, D, H) {
    if (H <= .14) return void g.kutu('ahsap', W, H, D, 0, 0, 0, .003, null, 'x'); const t = .02, n = say(1, Math.round(H / .32)); for (const x of [-1, 1]) g.kutu('ahsap', t, H, D, x * (W - t) / 2, 0, 0, .002); for (let i = 0; i <= n; i++) g.kutu('ahsap', W - 2 * t, t, D, 0, (H - t) * i / n, 0, .002, null, 'x');
  },
  baslik(g, W, D, H) { const a = az(.05, D * .5), n = kis(Math.round(W / .16), 3, 24), w = W / n, d = D - a; g.kutu('kumas', W, H, a, 0, 0, -D / 2 + a / 2, .01); for (let i = 0; i < n; i++) g.kutu('kumas', w - .002, H - .004, d + .01, -W / 2 + w * (i + .5), .002, D / 2 - d / 2 - .005, az(.03, w / 2, d / 2), p => { if (p.z > 0) p.z -= .3 * d * Math.abs(p.x / w * 2) ** 3; return p; }); },
  masalamba(g, W, D, H) {
    const R = az(W, D) / 2, s = kis(H * .42, .1, .32), y = H - s, r2 = R * .78, b = y + s * .1, k = az(R * .62, .09), t = .003; g.p('kumas2', lathe([[R, y], [r2, H], [r2 - t, H], [R - t, y], [R, y]], 64)); g.p('ayak', lathe([[0, 0], [k * .72, 0], ...akici([[k * .74, .004], [k * .8, b * .1], [k, b * .34], [k * .86, b * .6], [k * .42, b * .82], [.016, b * .93]]), [.008, b * .95], [.008, y + s * .45], [0, y + s * .45]], 48)); g.p('isik', new THREE.SphereGeometry(az(.032, s * .2), 20, 14), 0, y + s * .55, 0);
  },
  firin(g, W, D, H) {
    const mi = W / H > 1.42, t = .022; g.kutu('siyahmetal', W - .03, H - .02, D - t, 0, .01, -t / 2, .004); g.kutu('celik', W, H, t, 0, 0, D / 2 - t - .001 + t / 2 - .004, .004); const z = D / 2 - .004;
    if (mi) { const p = W * .2; g.kutu('siyah', W - p - .03, H - .05, .004, -p / 2, .025, z, .003); g.kutu('siyahmetal', W - p - .11, H - .13, .002, -p / 2, .065, z + .002, .001); g.boru('siyahmetal', V(W / 2 - p - .005, .05, z + .002), V(W / 2 - p - .005, H - .05, z + .002), .006); g.kutu('ekran', p - .04, .035, .003, W / 2 - p / 2 - .01, H - .085, z, .001); g.p('siyahmetal', uv(new THREE.CylinderGeometry(.022, .024, .008, 32)), W / 2 - p / 2 - .01, H * .38, z, Math.PI / 2); return; }
    const u = H * .17; g.kutu('siyah', W - .02, H - u - .025, .004, 0, .012, z, .003); g.kutu('ekran', W - .15, H - u - .2, .002, 0, .075, z + .002, .001); g.kutu('ekran', W * .22, u * .42, .003, 0, H - u * .72, z, .001); g.kutu('siyahmetal', W - .13, .012, .008, 0, H - u - .055, z, .004); for (const x of [-.32, .32]) g.p('siyahmetal', uv(new THREE.CylinderGeometry(.018, .02, .008, 32)), x * W, H - u * .52, z, Math.PI / 2);
  },
  ocak(g, W, D, H, r) {
    const gaz = /gazl|gozlu|dogal ?gaz|dokum|\blpg/.test(r.duz || ''), t = .008; g.kutu('siyahmetal', W - .05, say(.004, H - t), D - .05, 0, 0, 0, .004); g.kutu('siyah', W, t, D, 0, H - t - (gaz ? .03 : 0), 0, .004); const y = H + .0006, n = W > .72 ? [[-.31, -.2, .1], [-.31, .2, .08], [.31, -.2, .08], [.31, .2, .1], [0, 0, .12]] : W < .4 ? [[0, -.22, .08], [0, .2, .1]] : [[-.25, -.22, .1], [-.25, .2, .08], [.25, -.22, .08], [.25, .2, .1]];
    for (const [x, z, q] of n) { if (gaz) { const Y = H - .03; g.disk('celik', q * .6, .006, x * W, Y, z * D); g.disk('siyahmetal', q * .42, .016, x * W, Y, z * D); for (let i = 0; i < 2; i++) g.kutu('siyahmetal', q * 2.1, .01, .01, x * W, H - .01, z * D, .002).rotation.y = i * Math.PI / 2; for (const a of [-1, 1]) for (const b of [0, 1]) g.kutu('siyahmetal', .01, .022, .01, x * W + (b ? 0 : a * q), H - .03, z * D + (b ? a * q : 0), .002); } else g.p('metal', new THREE.RingGeometry(q - .002, q, 64), x * W, y, z * D, -Math.PI / 2); }
    if (!gaz) for (let i = -2; i < 3; i++) g.p('metal', new THREE.CircleGeometry(.005, 20), i * .035, y, D * .44, -Math.PI / 2);
  },
  klima(g, W, D, H) { g.kutu('plastik', W, H, D, 0, 0, 0, az(.05, D * .3)); const z = D / 2 - .0015; g.kutu('siyahmetal', W * .9, .011, .004, 0, H * .24, z, .001); g.kutu('siyahmetal', W * .9, .0016, .004, 0, H * .72, z, .0005); g.kutu('ekran', .05, .012, .004, W * .36, H * .5, z, .001); },
  aynadolap(g, W, D, H) { const n = say(1, Math.round(W / .42)); g.kutu('kapak', W, H, D - .02, 0, 0, -.01, .002); g.kutu('ayna', W - .002, H - .002, .004, 0, .001, D / 2 - .0025, .001); for (let i = 1; i < n; i++) g.kutu('siyahmetal', .003, H - .002, .001, -W / 2 + W * i / n, .001, D / 2 - .0002, .0002); },
  lavabo(g, W, D, H, r) {
    const kos = r.sekil === 'yuvarlak' || r.sekil === 'oval' ? 2 : r.sekil === 'kose' || W / D > 1.55 ? 11 : Math.abs(W - D) < .03 ? 2 : 4, a = W / 2, b = D / 2, asma = W > .5 && kos > 4, k = .012, i = asma ? .035 : .012, c = H * .985, ia = asma ? az(a - i, .29) : a - i, ib = b - i - (asma ? .03 : 0), z = asma ? .025 : 0, e = asma ? 5 : kos, tb = asma ? .93 : .62;
    g.p('seramik', halkaG([[0, a * tb, b * tb, kos], [H * .3, a * (tb + (1 - tb) * .55), b * (tb + (1 - tb) * .55), kos], [H * .75, a * (tb + (1 - tb) * .93), b * (tb + (1 - tb) * .93), kos], [c - .006, a * .997, b * .997, kos], [c, a, b, kos], [H, a - .003, b - .003, kos], [H, ia + .003, ib + .003, e, z], [H - .004, ia, ib, e, z], [H * .7, ia * .95, ib * .94, e, z], [H * .35, ia * .8, ib * .78, say(2, e * .7), z], [H * .2, ia * .45, ib * .45, 2.4, z], [H * .17, .03, .03, 2, z]]));
    g.disk('metal', .021, .004, 0, H * .17, z); if (asma) g.disk('siyahmetal', .017, .001, 0, H, -b + .035);
  },
  ayna(g, W, D, H, r) { const t = r.sekil === 'yuvarlak' || r.sekil === 'oval' ? 'yuvarlak' : r.sekil === 'kemer' ? 'kemer' : 'dik', d = say(.012, D), f = az(.014, W * .05); g.p('ayak', sekilG(W, H, t, f, d), 0, H / 2, -D / 2); g.p('siyahmetal', sekilG(W - f, H - f, t), 0, H / 2, -D / 2 + .001, 0, Math.PI, 0); g.p('ayna', sekilG(W - 2 * f + .001, H - 2 * f + .001, t), 0, H / 2, -D / 2 + d - .005); },
  klozet(g, W, D, H) {
    const dep = H > .58, h = dep ? az(.42, H * .52) : H, zt = dep ? az(.18, D * .28) : 0, a = W / 2, L = D - zt, b = L / 2, z = zt / 2, n = [7, 2.3], k = .036; g.p('seramik', halkaG(dep ? [[0, a * .62, b * .74, n, z - b * .2], [h * .35, a * .6, b * .72, n, z - b * .2], [h * .7, a * .86, b * .92, n, z - b * .06], [h - k, a * .985, b * .99, n, z]] : [[0, a * .5, b * .5, n, z - b * .48], [h * .16, a * .7, b * .7, n, z - b * .29], [h * .45, a * .88, b * .88, n, z - b * .11], [h - k, a * .985, b * .99, n, z]]));
    g.p('kapak', halkaG([[h - k + .002, a * .985, b * .985, n, z], [h - k + .008, a, b, n, z], [h - .008, a, b, n, z], [h - .001, a * .97, b * .975, n, z], [h, a * .9, b * .92, n, z]])); if (dep) { g.kutu('seramik', W * .98, H - h + .02, zt, 0, h - .02, -D / 2 + zt / 2, .02); g.disk('metal', .02, .004, 0, H - .001, -D / 2 + zt / 2); }
  },
  tekne(g, W, D, H) { const a = W / 2, b = D / 2, k = 44, c = az(.018, H * .4); g.p('seramik', halkaG([[0, a, b, k], [H - .004, a, b, k], [H, a - .004, b - .004, k], [H, a - .035, b - .035, k], [H - c, a - .05, b - .05, k], [H - c - .004, .06, .06, 2]], { N: 160 })); g.disk('metal', .045, .004, 0, H - c - .004, 0); },
  // armut koltuk (bean bag): yere oturan yumusak torba, arkasi yukselir, ustu one sarkar
  armut(g, W, D, H) { const a = W / 2, b = D / 2; g.p('kumas', halkaG([[0, a * .84, b * .84, 2.3], [H * .05, a * .97, b * .97, 2.2], [H * .18, a, b, 2.2], [H * .34, a * .97, b * .93, 2.2, -D * .03], [H * .5, a * .9, b * .76, 2.3, -D * .1], [H * .68, a * .78, b * .58, 2.3, -D * .18], [H * .85, a * .6, b * .4, 2.2, -D * .24], [H * .96, a * .36, b * .22, 2, -D * .27], [H, a * .1, b * .06, 2, -D * .28]])); },
  vazo(g, W, D, H) { const R = az(W, D) / 2, t = .004; g.p('kapak', lathe([[0, 0], [R * .55, 0], ...akici([[R * .58, H * .008], [R * .86, H * .18], [R, H * .4], [R * .86, H * .62], [R * .5, H * .82], [R * .42, H * .91], [R * .52, H * .992]]), [R * .5, H], [R * .5 - t, H - .002], [R * .42 - t, H * .9], [R * .4, H * .7], [0, H * .6]], 64)); }
};
const K = { ad: 'Kumaş', sinif: 'kumas', mal: 'kc9b99frou' }, A = { ad: 'Ayak', sinif: 'ayak', mal: 'a1d1d1e' }, O = { ad: 'Ahşap', sinif: 'dolap', mal: 'm19' }, B = { ad: 'Renk', sinif: 'dolap', mal: 'refeeea' };
// parca: panelde degistirilebilenler. urun: urunun renginin gidecegi parcalar. golge: yere basan esyanin golgesi (1 dolu, 0.35 ayakli)
export const PARCA = {
  kutu: { parca: { kapak: B }, urun: ['kapak'], golge: 1 }, hali: { parca: { hali: { ad: 'Halı', sinif: 'hali', mal: 'he8e0d2' } }, urun: ['hali'], grup: 'Halı ve perde' }, bank: { parca: { kumas: K, ahsap: O, ayak: A }, urun: ['kumas'], ahsapsa: ['kumas', 'ahsap'], golge: .4 }, ofis: { parca: { kumas: K, ayak: { ...A, mal: 'ac9cbcd' } }, urun: ['kumas'], golge: .35 }, bar: { parca: { kumas: K, ahsap: O, ayak: A }, urun: ['kumas'], golge: .3 },
  makyaj: { parca: { kapak: B, ayak: A }, urun: ['kapak'], golge: .6 }, yuvarlakmasa: { parca: { ahsap: { ...O, ad: 'Üst tabla' }, ayak: A }, urun: ['ahsap'], grup: 'Masa ve sehpa', golge: .35 }, raf: { parca: { ahsap: O }, urun: ['ahsap'] }, baslik: { parca: { kumas: K }, urun: ['kumas'], golge: 1 }, masalamba: { parca: { kumas2: { ...K, ad: 'Şapka', mal: 'ke6e0d4rou' }, ayak: { ...A, ad: 'Gövde' } }, urun: ['ayak'], acikta: ['kumas2'], grup: 'Aydınlatma' },
  firin: { parca: {}, urun: ['celik'] }, ocak: { parca: {}, urun: [] }, klima: { parca: {}, urun: ['plastik'] }, aynadolap: { parca: { kapak: B }, urun: ['kapak'] }, lavabo: { parca: {}, urun: ['seramik'] }, ayna: { parca: { ayak: { ...A, ad: 'Çerçeve' } }, urun: ['ayak'] }, klozet: { parca: { kapak: { ...B, ad: 'Kapak' } }, urun: ['seramik', 'kapak'] }, tekne: { parca: {}, urun: ['seramik'] }, vazo: { parca: { kapak: B }, urun: ['kapak'], grup: 'Süs' }, armut: { parca: { kumas: K }, urun: ['kumas'], golge: 1 }
};
export function kalipKur(ad, [W, D, H], r = {}) { const g = new Grup(); CIZ[ad](g, W, D, H, r); return g; }
// yere basan esyanin yumusak golgesi (disa 50 cm tasan karede)
const GT = {}; export function golgeDoku(w, d, k) {
  return GT[[w.toFixed(2), d.toFixed(2), k]] ||= (() => { const N = 96, b = new Uint8Array(N * N * 4), s = v => v * v * (3 - 2 * v); for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = Math.abs((i + .5) / N - .5) * (w + 1), y = Math.abs((j + .5) / N - .5) * (d + 1), u = Math.hypot(say(0, x - w / 2 + .03), say(0, y - d / 2 + .03)), t = s(kis(1 - u / .36, 0, 1)); b.fill(Math.round(255 * k * (u ? .42 * t * t : .8)), (j * N + i) * 4, (j * N + i) * 4 + 3); b[(j * N + i) * 4 + 3] = 255; } const t = new THREE.DataTexture(b, N, N); t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; })();
}
