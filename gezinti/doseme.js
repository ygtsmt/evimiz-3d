// Fotograftan doseme: fotografta isaretlenen karo, tahta ya da doku duzlestirilir, gercek olcusunde yeniden dizilir, derzi ve kabartmasi cizilir.
// Kayit (ham resim) IndexedDB'de durur. Malzeme tanimi kaydin adini ve ayarlari tasir: d = n = 'k:<kimlik>|<ayarlar>'. Geri al ve secenekler boyle kucuk kalir.
import * as THREE from 'three';
import { izdusum } from './kapifoto.js';

export const TIP = { karo: 'Fayans', parke: 'Parke', doku: 'Düz doku' }, DIZI = { duz: 'Düz', yarim: 'Kaydırmalı', sasirt: 'Karışık' };
export const PARLAK = { parlak: ['Parlak', .07], yari: ['Yarı mat', .26], mat: ['Mat', .5] };
export const sin = (v, a, b) => Math.max(a, Math.min(b, v)), hexYap = a => '#' + a.map(v => Math.round(sin(v, 0, 255)).toString(16).padStart(2, '0')).join('');
const uz = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), hx = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), HEX = /^#[0-9a-f]{6}$/i;
const LIN = Float32Array.from({ length: 256 }, (_, v) => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4), GAM = Uint8ClampedArray.from({ length: 4097 }, (_, i) => { const v = i / 4096; return Math.round(255 * (v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055)); }), gam = v => GAM[Math.min(4096, v * 4096 + .5 | 0)];
const zar = t => () => { t = (t + 0x6d2b79f5) | 0; let r = Math.imul(t ^ t >>> 15, 1 | t); r = r + Math.imul(r ^ r >>> 7, 61 | r) ^ r; return ((r ^ r >>> 14) >>> 0) / 4294967296; };
const tuval = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }, cx = c => c.getContext('2d', { willReadFrequently: true });

/** Isaretli alani duz resme cevirir. K: sol ust, sag ust, sag alt, sol alt (piksel). en, boy: alanin gercek olcusu (m) */
export function duzlestir(f, K, en, boy, EN = 1300) {
  const T = izdusum(K), pw = Math.max(uz(K[0], K[1]), uz(K[3], K[2])), ph = Math.max(uz(K[0], K[3]), uz(K[1], K[2])), k = Math.max(Math.min(Math.max(pw / en, ph / boy), 2400, EN / Math.max(en, boy)), 48 / Math.min(en, boy));
  const W = Math.round(en * k), H = Math.round(boy * k), c = tuval(W, H), x = cx(c), d = x.createImageData(W, H), s = cx(f.c).getImageData(0, 0, f.w, f.h).data, n = sin(Math.ceil(Math.max(pw / W, ph / H)), 1, 4), N = n * n;   // n: kuculturken alt ornek
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    let R = 0, Y = 0, B = 0; for (let b = 0; b < n; b++) for (let a = 0; a < n; a++) { let [X, Z] = T.foto((i + (a + .5) / n) / W, (j + (b + .5) / n) / H); X = sin(X - .5, 0, f.w - 1.001); Z = sin(Z - .5, 0, f.h - 1.001); const p = X | 0, q = Z | 0, u = X - p, v = Z - q, o = (q * f.w + p) * 4, e = o + f.w * 4, m = (1 - u) * (1 - v), l = u * (1 - v), r = (1 - u) * v, t = u * v; R += s[o] * m + s[o + 4] * l + s[e] * r + s[e + 4] * t; Y += s[o + 1] * m + s[o + 5] * l + s[e + 1] * r + s[e + 5] * t; B += s[o + 2] * m + s[o + 6] * l + s[e + 2] * r + s[e + 6] * t; }
    const q = (j * W + i) * 4; d.data[q] = R / N; d.data[q + 1] = Y / N; d.data[q + 2] = B / N; d.data[q + 3] = 255;
  }
  x.putImageData(d, 0, 0); return c;
}
/** Fotografin kendi isigini al: alan boyunca acilan/koyulasan ton duzlenir. kip: 2 egri, 1 yalniz egim, 0 dokunma. renk: notr isiktaki ortalama renk (biliniyorsa) */
function isikDuzle(c, renk, kip) {
  const W = c.width, H = c.height, x = cx(c), d = x.getImageData(0, 0, W, H), p = d.data, N = 12, A = new Float64Array(N * N), say = new Float64Array(N * N), m = [0, 0, 0], n = kip === 2 ? 5 : kip ? 3 : 1;
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const q = (j * W + i) * 4, k = (j * N / H | 0) * N + (i * N / W | 0), a = LIN[p[q]], b = LIN[p[q + 1]], e = LIN[p[q + 2]]; A[k] += a * .3 + b * .59 + e * .11; say[k]++; m[0] += a; m[1] += b; m[2] += e; }
  const yb = [...A].map((v, k) => Math.log(Math.max(v / Math.max(say[k], 1), 1e-4))), T = yb.map((_, k) => { const u = (k % N + .5) / N - .5, v = ((k / N | 0) + .5) / N - .5; return [1, u, v, u * u, v * v].slice(0, n); });
  const M = [...Array(n)].map((_, i) => [...Array(n)].map((_, j) => T.reduce((s, t) => s + t[i] * t[j], i === j ? 1e-6 : 0)).concat(T.reduce((s, t, k) => s + t[i] * yb[k], 0)));
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) if (j !== i) { const f = M[j][i] / M[i][i]; for (let k = i; k <= n; k++) M[j][k] -= f * M[i][k]; }
  const [q0, q1 = 0, q2 = 0, q3 = 0, q4 = 0] = M.map((r, i) => r[n] / r[i]), ort = yb.reduce((a, b) => a + b, 0) / yb.length, g = [1, 1, 1]; if (HEX.test(renk || '')) hx(renk).forEach((h, e) => g[e] = sin(LIN[h] / Math.max(m[e] / (W * H), 1e-3), .4, 3));
  const eg = Array.from({ length: W }, (_, i) => { const u = (i + .5) / W - .5; return q1 * u + q3 * u * u; });
  for (let j = 0; j < H; j++) { const v = (j + .5) / H - .5, s = ort - q0 - q2 * v - q4 * v * v; for (let i = 0; i < W; i++) { const k = Math.exp(sin(s - eg[i], -1, 1)), o = (j * W + i) * 4; for (let e = 0; e < 3; e++) p[o + e] = gam(LIN[p[o + e]] * k * g[e]); } }
  x.putImageData(d, 0, 0); return c;
}
const ortala = (c, x0 = 0, y0 = 0, w = c.width, h = c.height) => { const p = cx(c).getImageData(Math.round(x0), Math.round(y0), Math.max(1, Math.round(w)), Math.max(1, Math.round(h))).data, s = [0, 0, 0]; for (let i = 0; i < p.length; i += 4) for (let e = 0; e < 3; e++) s[e] += p[i + e]; return s.map(v => v / (p.length / 4)); };
/** Dizinin olcusu: kac karo yan yana ve alt alta, kac metrede tekrar eder */
export function olcek(k, a) {
  if (k.tip === 'doku') return { X: 1, Y: 1, w: a.tw, h: a.th }; const pk = k.tip === 'parke', kac = (t, e) => Math.max(1, Math.round((pk ? e : sin(t * 5, 1.2, 2.4)) / t)); let X = a.ds ? k.nx : kac(a.tw, 2.6), Y = a.ds ? k.ny : kac(a.th, 1.6);
  if (a.ds) { const t = Math.max(1, Math.floor(1 / (X * a.tw))), s = Math.max(1, Math.floor(1 / (Y * a.th))); X *= t; Y *= s; } if (a.dz === 'yarim' && Y % 2) Y *= a.ds ? 2 : 1, Y += a.ds ? 0 : 1; if (a.dz === 'sasirt') Y = Math.max(Y, 4); return { X, Y, w: +(X * a.tw).toFixed(4), h: +(Y * a.th).toFixed(4) };
}
const kayma = (dz, Y) => Array.from({ length: Y }, (_, j) => dz === 'yarim' ? j % 2 * .5 : dz === 'sasirt' ? [0, .37, .71, .18, .55, .86, .3, .64][j % 8] : 0);
const pk_ = k => k.tip === 'parke';
/** Duzlestirilmis resim + ayar -> {d, n} tuvalleri. k: {tip, nx, ny, kay, oe} (kay: resimde cift siralar yarim kaymis; oe: parkede resimdeki parcanin gercek boyu, tahta daha uzunsa parcalar eklenir) */
export function dizle(k, s, a, EN = 1920) {
  const { X, Y, w, h } = olcek(k, a), P = Math.min(EN / Math.max(w, h), 1500), W = Math.max(64, Math.round(w * P)), H = Math.max(64, Math.round(h * P)), c = tuval(W, H), x = cx(c), r = zar(7), sw = s.width / k.nx, sh = s.height / k.ny, kat_ = pk_(k) ? Math.max(1, Math.round(a.tw / Math.max(k.oe || a.tw, .1))) : 1, kay = kayma(a.dz, Y), pk = k.tip === 'parke', duz = k.tip === 'doku', kat = new Float32Array(X * Y).fill(1); x.imageSmoothingQuality = 'high';
  if (duz) dikissiz(x, s, W, H); else {
    // fotograftaki derz karonun kenarina bulasmasin: her karo biraz iceriden alinir
    const px = sw * (a.ds ? .012 : .02) + 1, py = sh * (pk ? .05 : a.ds ? .012 : .02) + 1, U = []; for (let j = 0; j < k.ny; j++) for (let i = 0; i < k.nx - (k.kay && j % 2 ? 1 : 0); i++) U.push([i + (k.kay && j % 2 ? .5 : 0), j]);
    // tonlar birbirine yaklasir: fotografta golgede kalan karo evde koyu durmasin; cok ayrik olan (ustunde bir sey duran, parlayan) hic kullanilmaz
    const ton = U.map(([i, j]) => { const [R, G, B] = ortala(s, i * sw + px, j * sh + py, sw - 2 * px, sh - 2 * py); return .3 * R + .59 * G + .11 * B; }), ot = [...ton].sort((p, q) => p - q)[ton.length >> 1], iyi = U.map((_, i) => i).filter(i => U.length < 4 || Math.abs(ton[i] - ot) < ot * .2 + 6); let son = -1;
    for (let j = 0; j < Y; j++) for (let i = 0; i < X; i++) {
      const y0 = Math.round(j * H / Y), y1 = Math.round((j + 1) * H / Y), x0 = Math.round((i + kay[j]) * W / X), x1 = Math.round((i + 1 + kay[j]) * W / X), en = x1 - x0, boy = y1 - y0; let e = iyi[r() * iyi.length | 0], t = r() * 4 | 0; if (e === son && iyi.length > 2) e = iyi[r() * iyi.length | 0]; son = e;
      const q = a.ds ? [i % k.nx, j % k.ny] : U[e]; if (a.ds) t = 0; else kat[j * X + i] = sin(((ot + 4) / (ton[e] + 4)) ** 1.4, .6, 1.7) * (1 + (r() - .5) * .05);
      const tahta = kat_ > 1 ? uzat(s, () => { const [, z] = U[iyi[r() * iyi.length | 0]]; return [px, z * sh + py, sw - 2 * px, sh - 2 * py]; }, kat_, en, boy, r) : null;
      for (const o of [0, -W]) { if (x1 + o <= 0 || x0 + o >= W) continue; x.save(); x.beginPath(); x.rect(x0 + o, y0, en, boy); x.clip(); x.translate(x0 + o + en / 2, y0 + boy / 2); x.scale(t & 1 ? -1 : 1, t & 2 ? -1 : 1); x.drawImage(tahta || s, ...(tahta ? [0, 0, tahta.width, tahta.height] : [q[0] * sw + px, q[1] * sh + py, sw - 2 * px, sh - 2 * py]), -en / 2, -boy / 2, en, boy); x.restore(); }
    }
  }
  const im = x.getImageData(0, 0, W, H), p = im.data, gc = hx(a.gc).map(v => LIN[v]), bev = pk ? .0016 : .0012, h_ = new Float32Array(W * H).fill(1), rk = [a.ac * (1 + a.si * .14), a.ac, a.ac * (1 - a.si * .2)], ay = Array.from({ length: W }, (_, i) => (i + .5) / W * X);
  for (let j = 0; j < H; j++) {
    const v = (j + .5) / H * Y, J = Math.min(Y - 1, v | 0), dy = Math.min(v - J, 1 - v + J) * a.th; for (let i = 0; i < W; i++) {
      const o = j * W + i, q = o * 4; if (duz) { for (let e = 0; e < 3; e++) p[q + e] = gam(LIN[p[q + e]] * rk[e]); continue; } let u = ay[i] - kay[J]; if (u < 0) u += X; const I = u | 0, f = u - I, d = Math.min(dy, Math.min(f, 1 - f) * a.tw) - a.gw / 2, g = sin(d * P + .5, 0, 1), t = kat[J * X + I % X];
      for (let e = 0; e < 3; e++) p[q + e] = gam(LIN[p[q + e]] * rk[e] * t * g + gc[e] * (1 - g)); h_[o] = d < 0 ? 0 : d >= bev ? 1 : .35 + .65 * Math.sqrt(d / bev);
    }
  }
  x.putImageData(im, 0, 0); return { d: c, n: duz ? null : kabart(h_, W, H, w, pk ? .0006 : .0008), w, h };
}
// resimdeki tahta parcasi gercek tahtadan kisaysa: parcalar birbirine eriyerek eklenir
function uzat(s, sec, n, en, boy, r) {
  const c = tuval(en, boy), x = cx(c), L = en / n, o = L * .45; for (let m = 0; m < n; m++) { const w = Math.ceil(L + (m ? o : 0)), t = tuval(w, boy), y = cx(t), k = r() * 4 | 0; y.save(); y.translate(w / 2, boy / 2); y.scale(k & 1 ? -1 : 1, k & 2 ? -1 : 1); y.imageSmoothingQuality = 'high'; y.drawImage(s, ...sec(), -w / 2, -boy / 2, w, boy); y.restore(); if (m) { const g = y.createLinearGradient(0, 0, o, 0); g.addColorStop(0, '#0000'); g.addColorStop(1, '#000'); y.globalCompositeOperation = 'destination-in'; y.fillStyle = g; y.fillRect(0, 0, w, boy); } x.drawImage(t, m ? Math.floor(m * L - o) : 0, 0); } return c;
}
function kabart(h, W, H, w, dist) {   // yukseklik -> normal resmi (katalog.py ile ayni yon)
  const c = tuval(W, H), x = cx(c), im = x.createImageData(W, H), p = im.data, q = dist / (2 * w / W); for (let j = 0; j < H; j++) { const u = (j ? j - 1 : H - 1) * W, v = (j < H - 1 ? j + 1 : 0) * W; for (let i = 0; i < W; i++) { const a = (h[j * W + (i ? i - 1 : W - 1)] - h[j * W + (i < W - 1 ? i + 1 : 0)]) * q, b = (h[v + i] - h[u + i]) * q, l = Math.hypot(a, b, 1), o = (j * W + i) * 4; p[o] = 127.5 * (a / l + 1); p[o + 1] = 127.5 * (b / l + 1); p[o + 2] = 127.5 * (1 / l + 1); p[o + 3] = 255; } } x.putImageData(im, 0, 0); return c;
}
function dikissiz(x, s, W, H) {   // karsi kenarlar ust uste eritilir
  const o = .14, w = Math.round(W * (1 + o)), h = Math.round(H * (1 + o)), t = tuval(w, h), tx = cx(t); tx.imageSmoothingQuality = 'high'; tx.drawImage(s, 0, 0, w, h); const a = tx.getImageData(0, 0, w, h).data, d = x.createImageData(W, H), ox = w - W, oy = h - H, y = v => v * v * (3 - 2 * v);
  for (let j = 0; j < H; j++) { const v = j < oy ? y((j + .5) / oy) : 1; for (let i = 0; i < W; i++) { const u = i < ox ? y((i + .5) / ox) : 1, q = (j * W + i) * 4, A = (j * w + i) * 4, B = A + W * 4, C = ((j + H) * w + i) * 4, D = C + W * 4; for (let e = 0; e < 3; e++) { const z = u < 1 ? a[A + e] * u + a[B + e] * (1 - u) : a[A + e]; d.data[q + e] = v < 1 ? z * v + (u < 1 ? a[C + e] * u + a[D + e] * (1 - u) : a[C + e]) * (1 - v) : z; } d.data[q + 3] = 255; } } x.putImageData(d, 0, 0);
}

// ------------------------------------------------------------ kayitlar ve ekran dokulari
const AY = ['tw', 'th', 'gw', 'gc', 'dz', 'ds', 'ac', 'si'], yaz = (id, a) => 'k:' + id + '|' + AY.map(k => a[k]).join('|'), coz = u => { const [b, ...p] = u.split('|'), a = {}; AY.forEach((k, i) => a[k] = k === 'gc' || k === 'dz' ? p[i] : +p[i]); return [b.slice(2), a]; };
const RESIM = /^data:image\/(webp|jpeg);base64,[\w+/=]+$/, tamam = k => k && /^[\w-]{3,40}$/.test(k.id) && TIP[k.tip] && RESIM.test(k.f) && k.f.length < 3e6 && [k.nx, k.ny].every(n => Number.isInteger(n) && n > 0 && n <= 40) && k.a && AY.every(q => q === 'gc' ? HEX.test(k.a.gc) : q === 'dz' ? DIZI[k.a.dz] : Number.isFinite(k.a[q])) && k.a.tw > .01 && k.a.th > .01 && k.a.tw < 9 && k.a.th < 9;
export function dosemeKur({ S, maxA }) {
  const K = new Map(), DUR = new Map(), KAY = new Map(), EN = matchMedia('(pointer: coarse)').matches ? 1100 : 1920;
  const db = () => new Promise((c, r) => { const q = indexedDB.open('ev3d-doku', 1); q.onupgradeneeded = () => q.result.createObjectStore('k', { keyPath: 'id' }); q.onsuccess = () => c(q.result); q.onerror = () => r(q.error); });
  const is = async (m, a, mod = 'readwrite') => { const d = await db(); return new Promise((c, r) => { const t = d.transaction('k', mod), q = t.objectStore('k')[m](...(a === undefined ? [] : [a])); t.oncomplete = () => { c(q.result); d.close(); }; t.onabort = t.onerror = () => { r(t.error || q.error); d.close(); }; }); };
  // silinen kayit hicbir duzende kalmadiysa bir hafta sonra gercekten silinir (acik baska sekme ya da geri al kullaniyor olabilir)
  async function yukle() { try { const l = await is('getAll', undefined, 'readonly'); let ad = null; try { ad = (localStorage.getItem('ev3d') || '') + (localStorage.getItem('ev3d-secenek') || ''); } catch { } for (const k of l) { if (k.silik && ad !== null && !ad.includes(`k:${k.id}|`) && Date.now() - k.silik > 6048e5) { is('delete', k.id).catch(() => { }); continue; } if (tamam(k)) K.set(k.id, k); } } catch (e) { console.warn('doseme', e); } }
  const sakla = async k => { k.kayitli = 1; K.set(k.id, k); try { await is('put', k); return true; } catch (e) { console.warn('doseme', e); return false; } };
  // ham resim -> isigi duzlenmis kaynak; desenli karoda ton duzleme deseni bozmasin
  const kaynak = (k, ds) => { const kip = ds ? k.nx * k.ny > 1 ? 0 : 1 : 2, a = k.id + kip; if (!KAY.has(a)) { KAY.set(a, (async () => { const i = new Image(); i.src = k.f; await i.decode(); const c = tuval(i.width, i.height); cx(c).drawImage(i, 0, 0); return isikDuzle(c, k.renk, kip); })()); if (KAY.size > 6) KAY.delete(KAY.keys().next().value); } return KAY.get(a); };
  const bos = () => { const c = tuval(8, 8), x = cx(c); x.fillStyle = '#c9c6c0'; x.fillRect(0, 0, 8, 8); return c; }, duzN = () => { const c = tuval(8, 8), x = cx(c); x.fillStyle = '#8080ff'; x.fillRect(0, 0, 8, 8); return c; };
  /** uygulama.js doku() buraya sorar: hemen bos doku doner, resmi hazir olunca dolar */
  function doku(u, renk) {
    let s = DUR.get(u); if (!s) {
      const y = r => { const t = new THREE.Texture(); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = maxA; if (r) t.colorSpace = THREE.SRGBColorSpace; t.klon = new Set(); return t; }; DUR.set(u, s = { d: y(1), n: y(0) }); const [id, a] = coz(u), k = K.get(id);
      (async () => { let r; try { r = dizle(k, await kaynak(k, a.ds), a, EN); } catch (e) { console.warn('doseme', u, e); r = {}; } s.d.image = r.d || bos(); s.n.image = r.n || duzN(); for (const t of [s.d, s.n]) for (const q of [t, ...t.klon]) q.needsUpdate = true; })(); clearTimeout(doku.b); doku.b = setTimeout(bosalt, 3000);
    }
    return renk ? s.d : s.n;
  }
  function bosalt() { if (DUR.size < 5) return; const v = new Set(Object.values(S.durum.yuzey).map(t => t.d)); for (const [u, s] of DUR) if (!v.has(u)) { DUR.delete(u); for (const t of [s.d, s.n]) for (const q of [t, ...t.klon]) q.dispose(); } }   // denenip birakilan ayarlar ekran bellegini doldurmasin
  const tanim = (k, a = k.a, pr = k.pr) => { const u = yaz(k.id, a), o = olcek(k, a); return { id: 'k:' + k.id, ad: k.ad, grup: 'Senin eklediklerin', sinif: ['zemin', 'duvar'], d: u, n: u, w: o.w, h: o.h, r: PARLAK[pr]?.[1] ?? .26, ns: k.tip === 'parke' ? .5 : .7, rot: a.rot || 0, k: { a, pr } }; };
  const kucuk = new Map(), resim = (k, a = k.a) => { const u = yaz(k.id, a); if (!kucuk.has(u)) kucuk.set(u, kaynak(k, a.ds).then(s => { const o = olcek(k, a), r = dizle(k, s, { ...a, gw: Math.max(a.gw, Math.max(o.w, o.h) / 200) }, 220), c = tuval(160, 160), e = Math.min(r.d.width, r.d.height); cx(c).drawImage(r.d, 0, 0, e, e, 0, 0, 160, 160); return c.toDataURL('image/jpeg', .85); }).catch(() => { kucuk.delete(u); return k.f; })); return kucuk.get(u); };
  return {
    yukle, sakla, gecici: k => K.set(k.id, k), doku, tanim, resim, bul: id => K.get(id), kimden: t => t?.d?.startsWith('k:') ? K.get(coz(t.d)[0]) : null, liste: () => [...K.values()].filter(k => !k.silik && k.kayitli).sort((a, b) => b.z - a.z), DUR,
    sil: id => { const k = K.get(id); if (k) { k.silik = Date.now(); is('put', k).catch(() => { }); } },
    // kayitli secenekle birlikte giden / gelen kayitlar
    kullanilan: d => [...new Set(Object.values(d.yuzey || {}).filter(t => t?.d?.startsWith?.('k:')).map(t => coz(t.d)[0]))].map(i => K.get(i)).filter(Boolean).map(({ silik, ...k }) => k),
    al: async l => { for (const k of Array.isArray(l) ? l.slice(0, 40) : []) if (tamam(k) && !K.has(k.id)) await sakla({ ...k, silik: undefined }); },
  };
}
