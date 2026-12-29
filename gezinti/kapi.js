// Ic kapilar: modeli, rengi, kasasi ve kolu secilen yeni kapi. Eski kapinin (Kapi_X_Kanat, Kapi_X_Kasa) yerine cizilir.
// Desen: { g, y (mm), l: [{ t, p: [[x, y], …], k (kapali mi), … }] }; x menteseden kilide, y yukaridan asagi.
//   gomme: cokuk alan (z derinlik, f: dik | pah | klasik) · kanal: cizgi (w en, z derinlik, f: v | u) · cita: disari cikik serit · cam: (f: buzlu | seffaf | yivli)
// Isik: eski kapinin pisirilmis isigi okunup yeni kapinin kucuk isik resmine aktarilir (isikYaz), desenin golgesi odanin yansima kupunden gelir.
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const V3 = THREE.Vector3, V2 = THREE.Vector2, RAD = Math.PI / 180;
const KP0 = .070, PK = .016, KT = .040, ML = .0165, OY = .0045, ALT = .009, IC = .012, YAN = .0015, BOSLUK = .004;   // pervaz eni (ev.json kapilar p ile degisir) ve kalinligi, kanat kalinligi, mentese ekseni, kanat yuzu, alt bosluk, kasa ici, dayama, kenar payi
const KOLY = 1.0, KOLX = .055;

// ------------------------------------------------------------ hazir modeller
const kut = (x, y, g, b) => [[x, y], [x + g, y], [x + g, y + b], [x, y + b]];
const gom = (x, y, g, b, z = 9, f = 'dik') => ({ t: 'gomme', p: kut(x, y, g, b), k: 1, z, f });
const kan = (p, k = 0, w = 8, z = 4.5, f = 'v') => ({ t: 'kanal', p, k, w, z, f });
const cam = (x, y, g, b, f = 'buzlu') => [{ t: 'cam', p: kut(x, y, g, b), k: 1, f }, { t: 'cita', p: kut(x - 7, y - 7, g + 14, b + 14), k: 1, w: 14, z: 5 }];
const egri = (f, n = 40) => Array.from({ length: n + 1 }, (_, i) => f(i / n));
const bol = (y0, y1, n, ara) => { const b = (y1 - y0 - ara * (n - 1)) / n; return Array.from({ length: n }, (_, i) => [y0 + i * (b + ara), b]); };
const kemer = (x, y, g, b, r) => [[x, y + r], ...egri(t => [x + g * t, y + r - r * Math.sin(Math.PI * t) ** .85], 36).slice(1, -1), [x + g, y + r], [x + g, y + b], [x, y + b]];
export const MODEL = [
  { id: 'duz', ad: 'Düz', f: () => [] },
  { id: 'cerceve1', ad: 'Tek çerçeve', f: (w, h) => [gom(w * .176, h * .066, w * .648, h * .804)] },
  { id: 'cerceve2', ad: 'İki çerçeve', f: (w, h) => [gom(125, 125, w - 250, h * .5), gom(125, 125 + h * .5 + 125, w - 250, h - h * .5 - 125 * 2 - 210)] },
  { id: 'cerceve4', ad: 'Dört çerçeve', f: (w, h) => bol(120, h - 180, 4, 95).map(([y, b]) => gom(120, y, w - 240, b)) },
  { id: 'klasik2', ad: 'Klasik iki pano', f: (w, h) => [gom(118, 125, w - 236, h * .52, 9, 'klasik'), gom(118, 125 + h * .52 + 130, w - 236, h * .48 - 125 - 130 - 200, 9, 'klasik')] },
  { id: 'klasik6', ad: 'Klasik altı pano', f: (w, h) => { const g = (w - 105 * 2 - 85) / 2; return [[120, h * .12], [120 + h * .12 + 95, h * .36], [120 + h * .48 + 95 + 150, h - (120 + h * .48 + 245) - 200]].flatMap(([y, b]) => [105, 105 + g + 85].map(x => gom(x, y, g, b, 8, 'klasik'))); } },
  { id: 'kemerli', ad: 'Kemerli', f: (w, h) => [{ t: 'gomme', p: kemer(118, 120, w - 236, h * .54, 95), k: 1, z: 9, f: 'klasik' }, gom(118, 120 + h * .54 + 125, w - 236, h * .46 - 120 - 125 - 195, 9, 'klasik')] },
  { id: 'cizgicerceve', ad: 'Çizgi çerçeve', f: (w, h) => [kan(kut(110, 110, w - 220, h - 290), 1), kan(kut(145, 145, w - 290, h - 360), 1, 5, 3)] },
  { id: 'yatay', ad: 'Yatay çizgi', f: (w, h) => bol(h * .1, h * .9, 5, 0).slice(0, 5).map(([y]) => kan([[-20, y + h * .08], [w + 20, y + h * .08]], 0, 9, 5)) },
  { id: 'yandik', ad: 'Dik ve yatay çizgi', f: (w, h) => [kan([[w * .3, -20], [w * .3, h + 20]], 0, 9, 5), ...[.18, .36, .54, .72, .9].map(t => kan([[w * .3, h * t], [w + 20, h * t]], 0, 9, 5))] },
  { id: 'lambri', ad: 'Dikey lambri', f: (w, h) => { const n = Math.max(5, Math.round(w / 95)); return Array.from({ length: n - 1 }, (_, i) => kan([[w * (i + 1) / n, -20], [w * (i + 1) / n, h + 20]], 0, 8, 4.5)); } },
  { id: 'fitil', ad: 'İnce fitilli', f: (w, h) => { const x0 = w * .3, x1 = w * .7, n = Math.round((x1 - x0) / 20); return Array.from({ length: n + 1 }, (_, i) => kan([[x0 + (x1 - x0) * i / n, -20], [x0 + (x1 - x0) * i / n, h + 20]], 0, 15, 6, 'u')); } },
  { id: 'kareler', ad: 'İç içe kareler', f: (w, h) => bol(130, h - 200, 3, 70).flatMap(([y, b]) => [kan(kut(130, y, w - 260, b), 1), kan(kut(175, y + 45, w - 350, b - 90), 1, 6, 3.5)]) },
  { id: 'balik', ad: 'Balık sırtı', f: (w, h) => [kan([[w / 2, -20], [w / 2, h + 20]], 0, 7, 4), ...Array.from({ length: Math.ceil(h / 150) + 3 }, (_, i) => i * 150 - 150).flatMap(y => [kan([[-20, y + 20], [w / 2, y + w / 2]], 0, 7, 4), kan([[w + 20, y + 20], [w / 2, y + w / 2]], 0, 7, 4)])] },
  { id: 'capraz', ad: 'Çapraz çizgi', f: (w, h) => [-.52, -.12, .28, .68].flatMap(t => [kan([[-20, h * t + h * .45], [w + 20, h * t]], 0, 8, 4.5)]).concat([kan([[w * .28, -20], [w * .28, h + 20]], 0, 8, 4.5)]) },
  { id: 'dalga', ad: 'Dalgalı', f: (w, h) => [.26, .38, .5, .62, .74].map((x, i) => kan(egri(t => [w * x + Math.sin(t * Math.PI * 2.4 + i * .35) * w * .1, -20 + (h + 40) * t], 90), 0, 9, 5, 'u')) },
  { id: 'camli1', ad: 'Buzlu camlı', f: (w, h) => [...cam(w * .24, 170, w * .52, h * .55), gom(w * .24 - 14, h * .55 + 170 + 110, w * .52 + 28, h - (h * .55 + 280) - 190)] },
  { id: 'camserit', ad: 'İnce camlı', f: (w, h) => [...cam(w * .2, 200, w * .16, h - 430), ...[.25, .5, .75].map(t => kan([[w * .2 + w * .16 + 40, 200 + (h - 430) * t], [w + 20, 200 + (h - 430) * t]], 0, 8, 4.5))] },
  { id: 'camli3', ad: 'Üç camlı', f: (w, h) => bol(150, h - 210, 3, 70).flatMap(([y, b]) => cam(130, y, w - 260, b)) },
  { id: 'tamcam', ad: 'Boydan cam', f: (w, h) => bol(75, h - 110, 4, 32).flatMap(([y, b]) => [{ t: 'cam', p: kut(75, y, w - 150, b), k: 1, f: 'yivli' }]) },
];
const RENK = [['Beyaz', '#f1f0ec'], ['Kırık beyaz', '#e8e2d5'], ['Krem', '#ddd0b8'], ['Kaşmir', '#cdc0af'], ['Vizon', '#9d9083'], ['Açık gri', '#c6c8c7'], ['Gri', '#8b8f91'], ['Antrasit', '#3b3d40'], ['Siyah', '#1a1a1b'], ['Adaçayı', '#8f9c86'], ['Zeytin', '#5f6549'], ['Koyu yeşil', '#24392f'], ['Mavi gri', '#7f93a1'], ['Lacivert', '#263850'], ['Pudra', '#d9bdb1'], ['Bordo', '#5b2429']].map(([ad, c]) => ({ id: 'k' + c.slice(1), ad, c, r: .42 }));
const KOLT = [['yuvarlak', 'Yuvarlak'], ['kare', 'Köşeli'], ['uzun', 'Uzun plakalı']], KOLR = { krom: ['Mat krom', { c: '#c4c1bb', r: .3, m: 1 }], siyah: ['Siyah', { c: '#1c1c1d', r: .42, m: .2 }], altin: ['Altın', { c: '#c7a25c', r: .28, m: 1 }], bronz: ['Bronz', { c: '#6e5338', r: .38, m: .9 }] };

// ------------------------------------------------------------ desen -> kabartma ve golge resmi
const olcekle = (des, w, h) => { const a = w / des.g, b = h / des.y; return des.l.map(q => ({ ...q, p: q.p.map(([x, y]) => [x * a, y * b]) })); };
const PROFIL = { dik: z => [[0, 0], [1.6, z]], pah: z => [[0, 0], [z * 1.3, z]], klasik: z => [[0, 0], [2.5, .32], [6, .4], [13, .92], [17, 1], [23, 1], [31, .86], [62, .3]].map(([a, b]) => [a, b * z]) };
const ara = (P, d) => { for (let i = 1; i < P.length; i++) if (d <= P[i][0]) { const [a, b] = P[i - 1], [c, e] = P[i]; return b + (e - b) * (d - a) / (c - a); } return P.at(-1)[1]; };
const EN = 16;   // mm: resimdeki en buyuk derinlik
const iz = (x, q, s) => { x.beginPath(); q.p.forEach(([a, b], i) => i ? x.lineTo(a * s, b * s) : x.moveTo(a * s, b * s)); if (q.k) x.closePath(); };
function kabartma(l, w, h, H) {   // Float32 yukseklik (mm), yukaridan asagi satirlar
  const s = H / h, W = Math.max(8, Math.round(w * s)), tuv = () => { const c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d', { willReadFrequently: true }); x.fillStyle = '#000'; x.fillRect(0, 0, W, H); x.lineJoin = 'miter'; x.miterLimit = 12; return x; }, A = tuv(), C = tuv(), bay = z => Math.max(0, Math.min(255, Math.round(z / EN * 255)));
  const G = new Float32Array(W * H), duzKut = q => q.k && q.p.length === 4 && q.p.every(([a, b], i) => { const [c, e] = q.p[(i + 1) % 4]; return Math.abs(a - c) < .5 || Math.abs(b - e) < .5; });   // duz dikdortgen: uzaklik hesapla bulunur, basamaklanmaz
  for (const q of l) if (q.t === 'gomme') {
    const P = PROFIL[q.f in PROFIL ? q.f : 'dik'](Math.min(q.z || 8, EN)), son = P.at(-1);
    if (duzKut(q)) { const X = q.p.map(a => a[0]), Y = q.p.map(a => a[1]), x0 = Math.min(...X), x1 = Math.max(...X), y0 = Math.min(...Y), y1 = Math.max(...Y); for (let j = Math.max(0, Math.floor(y0 * s)); j < Math.min(H, y1 * s); j++) for (let i = Math.max(0, Math.floor(x0 * s)); i < Math.min(W, x1 * s); i++) { const u = (i + .5) / s, v = (j + .5) / s, m = Math.min(u - x0, x1 - u, v - y0, y1 - v); if (m > 0) G[j * W + i] = m >= son[0] ? son[1] : ara(P, m); } continue; }
    A.lineJoin = q.p.length > 8 ? 'round' : 'miter'; A.save(); iz(A, q, s); A.clip(); A.fillStyle = `rgb(${bay(son[1])},0,0)`; A.fillRect(0, 0, W, H);
    for (let d = son[0] * s; d > .2; d -= .6) { const v = bay(ara(P, d / s)); A.strokeStyle = `rgb(${v},0,0)`; A.lineWidth = d * 2; iz(A, q, s); A.stroke(); } A.restore();
  }
  C.globalCompositeOperation = 'lighten';
  for (const q of l) if (q.t === 'kanal' || q.t === 'cita') {
    const y = Math.max(1, (q.w || 8) / 2 * s); C.lineCap = q.t === 'kanal' ? 'round' : 'butt'; C.lineJoin = q.p.length > 8 ? 'round' : 'miter';
    for (let d = y; d > .05; d -= .5) { const t = d / y, v = bay((q.z || 4) * (q.t === 'cita' || q.f === 'u' ? Math.sqrt(1 - t * t) : 1 - t)); C.strokeStyle = q.t === 'kanal' ? `rgb(${v},0,0)` : `rgb(0,${v},0)`; C.lineWidth = d * 2; iz(C, q, s); C.stroke(); }
  }
  const a = A.getImageData(0, 0, W, H).data, c = C.getImageData(0, 0, W, H).data, n = W * H, k = EN / 255; let y = new Float32Array(n), z = new Float32Array(n);
  for (let i = 0; i < n; i++) y[i] = (c[i * 4 + 1] - a[i * 4] - c[i * 4]) * k - G[i];
  const R = 1.8 * s, yuv = d => d >= R ? 0 : (1 - Math.sqrt(1 - (1 - d / R) ** 2)) * 1.8;   // kanadin kenari hafif yuvarlak
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const d = Math.min(i + .5, j + .5, W - i - .5, H - j - .5); if (d < R) y[j * W + i] -= yuv(d); }
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const o = j * W; z[o + i] = (y[o + Math.max(0, i - 1)] + 2 * y[o + i] + y[o + Math.min(W - 1, i + 1)]) / 4; }
  for (let j = 0; j < H; j++) { const u = Math.max(0, j - 1) * W, o = j * W, d = Math.min(H - 1, j + 1) * W; for (let i = 0; i < W; i++) y[o + i] = (z[u + i] + 2 * z[o + i] + z[d + i]) / 4; }
  return { W, H, s, y };
}
function bulanik(y, W, H, r) {   // kutu bulanikligi (iki gecis), kenarlar uzatilir
  const t = new Float32Array(W * H), o = new Float32Array(W * H), n = 2 * r + 1;
  for (let j = 0; j < H; j++) { const b = j * W; let s = y[b] * (r + 1); for (let i = 0; i < r; i++) s += y[b + Math.min(W - 1, i)]; for (let i = 0; i < W; i++) { s += y[b + Math.min(W - 1, i + r)] - (i ? y[b + Math.max(0, i - r - 1)] : y[b]); t[b + i] = s / n; } }
  for (let i = 0; i < W; i++) { let s = t[i] * (r + 1); for (let j = 0; j < r; j++) s += t[Math.min(H - 1, j) * W + i]; for (let j = 0; j < H; j++) { s += t[Math.min(H - 1, j + r) * W + i] - (j ? t[Math.max(0, j - r - 1) * W + i] : t[i]); o[j * W + i] = s / n; } }
  return o;
}
function dokular(l, w, h, H) {
  const { W, y, s } = kabartma(l, w, h, H), n = new Uint8Array(W * H * 4), a = new Uint8Array(W * H), b1 = bulanik(y, W, H, Math.max(1, Math.round(5 * s))), b2 = bulanik(y, W, H, Math.max(1, Math.round(17 * s)));
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) {
    const o = j * W + i, e = (H - 1 - j) * W + i, dx = (y[j * W + Math.min(W - 1, i + 1)] - y[j * W + Math.max(0, i - 1)]) * s / 2, dy = (y[Math.max(0, j - 1) * W + i] - y[Math.min(H - 1, j + 1) * W + i]) * s / 2, L = Math.hypot(dx, dy, 1);
    n[e * 4] = 127.5 * (1 - dx / L) + .5; n[e * 4 + 1] = 127.5 * (1 - dy / L) + .5; n[e * 4 + 2] = 127.5 * (1 + 1 / L) + .5; n[e * 4 + 3] = 255;
    a[e] = 255 * Math.max(.25, Math.exp(-Math.max(0, b1[o] - y[o]) * .085 - Math.max(0, b2[o] - y[o]) * .045));
  }
  return { W, H, n, a };
}
/** Panel resmi: kapinin onden kucuk cizimi (mentese solda) */
export function kapiResim(l, w, h, tanim, kolRenk, foto) {
  const H = 420, { W, n, a } = dokular(l.map(q => q.t === 'kanal' ? { ...q, w: Math.max(q.w || 8, 12) * 1.25, z: Math.min(14, (q.z || 4) * 2) } : q), w, h, H), c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'), k = new THREE.Color(tanim?.d ? tanim.ort || '#a9784a' : tanim?.c || '#f1f0ec'), d = x.createImageData(W, H), rk = [k.r, k.g, k.b], sR = v => 255 * (v <= .0031308 ? v * 12.92 : 1.055 * v ** (1 / 2.4) - .055);
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { const e = ((H - 1 - j) * W + i), q = (j * W + i) * 4, g = Math.max(0, (.42 + (n[e * 4] / 127.5 - 1) * -.55 + (n[e * 4 + 1] / 127.5 - 1) * .75 + (n[e * 4 + 2] / 127.5 - 1) * .5)) * (a[e] / 255) ** 1.6; for (let m = 0; m < 3; m++) d.data[q + m] = Math.min(255, sR(rk[m] * g)); d.data[q + 3] = 255; }
  x.putImageData(d, 0, 0); if (foto) x.drawImage(foto, 0, 0, W, H); const s = H / h;
  for (const q of l) if (q.t === 'cam') { iz(x, q, s); const g = x.createLinearGradient(0, 0, W, H); g.addColorStop(0, '#dfe8ea'); g.addColorStop(1, '#aebcc0'); x.fillStyle = g; x.fill(); }
  const X = W - KOLX * 1000 * s, Y = H - KOLY * 1000 * s; x.fillStyle = kolRenk || '#8d8b86'; x.beginPath(); x.arc(X, Y, 5, 0, 7); x.fill(); x.fillRect(X - 23, Y - 1.8, 23, 3.6); x.beginPath(); x.arc(X, Y + 15, 4.4, 0, 7); x.fill(); return c.toDataURL('image/webp', .85);
}

// ------------------------------------------------------------ geometri
class Yuzler {   // dortgen ve ucgenlerden parca; yerel (x, y, z yukari) -> three (x, z, -y)
  constructor() { this.p = []; this.n = []; this.u = []; this.i = []; }
  ucgen(A, B, C, n, u, i) { const a = new V3(...B).sub(new V3(...A)).cross(new V3(...C).sub(new V3(...A))), t = a.dot(new V3(...n)) < 0 ? [0, 2, 1] : [0, 1, 2], P = [A, B, C]; for (const j of t) { this.p.push(P[j][0], P[j][2], -P[j][1]); this.n.push(n[0], n[2], -n[1]); this.u.push(...u[j]); this.i.push(...i[j]); } }
  dort(A, B, C, D, n, u, i) { this.ucgen(A, B, C, n, [u[0], u[1], u[2]], [i[0], i[1], i[2]]); this.ucgen(A, C, D, n, [u[0], u[2], u[3]], [i[0], i[2], i[3]]); }
  bitir() { const g = new THREE.BufferGeometry(); for (const [k, a, n] of [['position', this.p, 3], ['normal', this.n, 3], ['uv', this.u, 2], ['uv1', this.i, 2]]) g.setAttribute(k, new THREE.Float32BufferAttribute(a, n)); return g; }
}
// isik resmi: bolgeler yan yana, her birinin cevresinde bir sira pay
const SAT = 16, BOLGE = {}; let GEN = 0; for (const [ad, n] of [['hol', 8], ['oda', 8], ['sol', 3], ['sag', 3], ['ust', 3], ['kh', 8], ['ko', 8], ['uc', 1], ['men', 1], ['dip', 1]]) { BOLGE[ad] = { x: GEN + 1, n }; GEN += n + 2; }
const YUK = SAT + 2, iv = (b, i, j) => [(BOLGE[b].x + .5 + Math.max(-.9, Math.min(BOLGE[b].n - .1, i * (BOLGE[b].n - 1)))) / GEN, (1.5 + Math.max(-.9, Math.min(SAT - .1, j * (SAT - 1)))) / YUK];   // i, j: 0..1
function kasaKur(q) {
  const { w, h, T } = q, KP = q.p || KP0, ys = T - .030, c = .002, e = .004, L = Math.hypot, ho = new Yuzler(), od = new Yuzler();
  const bh = (x, y, z) => iv('hol', (x + .02) / (w + .04), (z - .04) / (h - .02)), bo = (x, y, z) => iv('oda', (x + .02) / (w + .04), (z - .04) / (h - .02));
  const supur = (G, P) => { let s = 0; for (let m = 1; m < P.length; m++) { const [a, b, r] = P[m - 1], [a2, b2] = P[m], d = L(a2 - a, b2 - b), n = [-(b2 - b) / d, (a2 - a) / d], yol = (A, B) => [[A, B, 0], [A, B, h - A], [w - A, B, h - A], [w - A, B, 0]], U = yol(a, b), V = yol(a2, b2);
    [['sol', [n[0], n[1], 0]], ['ust', [0, n[1], -n[0]]], ['sag', [-n[0], n[1], 0]]].forEach(([yan, N], i) => { const K = [U[i], U[i + 1], V[i + 1], V[i]], boy = p => i === 1 ? p[0] : p[2], isik = p => r === 'dip' ? iv('dip', 0, p[2] / h) : r === 'ic' ? iv(yan, -p[1] / ys, i === 1 ? p[0] / w : (p[2] - .04) / (h - .07)) : r === 'oda' ? bo(...p) : bh(...p); G.dort(...K, N, K.map((p, j) => [j < 2 ? s : s + d, boy(p)]), K.map(isik)); }); s += d; } };
  supur(ho, [[-KP, 0], [-KP, PK - c], [-KP + c, PK], [e - c, PK], [e, PK - c], [e, -.001], [IC, -.001, 'ic'], [IC, -ys]]);
  supur(od, [[IC, -ys, 'dip'], [YAN, -ys, 'dip'], [YAN, -T, 'oda'], [YAN, -T - PK + c, 'oda'], [YAN - c, -T - PK, 'oda'], [-KP + c, -T - PK, 'oda'], [-KP, -T - PK + c, 'oda'], [-KP, -T]]);
  return [ho.bitir(), od.bitir()];
}
function kanatKur(k, lw, lh, delik) {   // hol yuzu, oda yuzu, kenarlar; delik: cam bosluklari (m, alttan)
  const ya = OY, yb = OY + KT, X = s => k * (BOSLUK + s), dis = [[0, 0], [lw, 0], [lw, lh], [0, lh]].map(a => new V2(...a)), ic = delik.map(d => { const v = d.map(a => new V2(...a)); return THREE.ShapeUtils.isClockWise(v) ? v : v.reverse(); }), F = THREE.ShapeUtils.triangulateShape(dis, ic), N = [...dis, ...ic.flat()], c = .0012, sonuc = [];
  const i1 = (b, s, z) => iv(b, (s - .04) / (lw - .08), (z - .04) / (lh - .08));
  for (const [b, y, n] of [['kh', yb, 1], ['ko', ya, -1]]) { const G = new Yuzler(); for (const f of F) { const q = f.map(i => N[i]); G.ucgen(...q.map(v => [X(v.x), y, v.y]), [0, n, 0], q.map(v => [v.x, v.y]), q.map(v => i1(b, v.x, v.y))); } sonuc.push(G.bitir()); }
  const G = new Yuzler(), kenar = (a, b, n, r) => { const u = r ? z => [iv(r, 0, z / lh), iv(r, 0, z / lh)] : null; G.dort([X(a.x), ya, a.y], [X(b.x), ya, b.y], [X(b.x), yb, b.y], [X(a.x), yb, a.y], n, [[0, a.y + a.x], [0, b.y + b.x], [KT, b.y + b.x], [KT, a.y + a.x]], r ? [u(a.y)[0], u(b.y)[0], u(b.y)[1], u(a.y)[1]] : [i1('ko', a.x, a.y), i1('ko', b.x, b.y), i1('kh', b.x, b.y), i1('kh', a.x, a.y)]); };
  kenar(dis[1], dis[2], [k, 0, 0], 'uc'); kenar(dis[3], dis[0], [-k, 0, 0], 'men'); kenar(dis[2], dis[3], [0, 0, 1]); kenar(dis[0], dis[1], [0, 0, -1]);
  for (const d of ic) d.forEach((a, i) => { const b = d[(i + 1) % d.length], m = Math.hypot(b.x - a.x, b.y - a.y); if (m > 1e-6) kenar(a, b, [-k * (b.y - a.y) / m, 0, (b.x - a.x) / m]); });   // saat yonunde delik: bosluga bakan yuz solda
  sonuc.push(G.bitir()); return sonuc;
}
const kole = {}, kolAd = Object.fromEntries(KOLT);
function kolKur(tip) {   // X menteseye dogru, Y yukari, Z kanattan disari
  if (kole[tip]) return kole[tip]; const P = [], ek = (g, koyu) => { g = g.index ? g.toNonIndexed() : g; const c = new Float32Array(g.attributes.position.count * 3).fill(koyu ? .015 : 1); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); for (const a of Object.keys(g.attributes)) if (!['position', 'normal', 'color'].includes(a)) g.deleteAttribute(a); P.push(g); };
  const pul = (r, y, z = .009) => ek(new THREE.LatheGeometry([[0, z], [r - .0016, z], [r - .0004, z - .0005], [r, z - .0018], [r, 0]].map(a => new V2(...a)).reverse(), 48).rotateX(Math.PI / 2).translate(0, y, 0)), plaka = (g, b, y, z, r) => { const s = new THREE.Shape(), a = g / 2 - .0008, d = b / 2 - .0008; s.moveTo(-a + r, -d).lineTo(a - r, -d).absarc(a - r, -d + r, r, -Math.PI / 2, 0).lineTo(a, d - r).absarc(a - r, d - r, r, 0, Math.PI / 2).lineTo(-a + r, d).absarc(-a + r, d - r, r, Math.PI / 2, Math.PI).lineTo(-a, -d + r).absarc(-a + r, -d + r, r, Math.PI, Math.PI * 1.5); ek(new THREE.ExtrudeGeometry(s, { depth: z - .0008, bevelThickness: .0008, bevelSize: .0008, bevelSegments: 2, curveSegments: 8 }).translate(0, y, 0)); };
  const cep = (y, z) => { ek(new THREE.CylinderGeometry(.0036, .0036, .0006, 20).rotateX(Math.PI / 2).translate(0, y + .003, z), 1); ek(new THREE.BoxGeometry(.0034, .011, .0006).translate(0, y - .0045, z), 1); };
  if (tip === 'kare') { plaka(.052, .052, 0, .009, .002); plaka(.052, .052, -.075, .009, .002); cep(-.075, .0093); ek(new THREE.CylinderGeometry(.008, .008, .034, 24).rotateX(Math.PI / 2).translate(0, 0, .026)); const s = new THREE.ExtrudeGeometry(new THREE.Shape([[-.0095, -.0095], [.122, -.0095], [.122, .0095], [-.0095, .0095]].map(a => new V2(...a))), { depth: .0085, bevelThickness: .0008, bevelSize: .0008, bevelSegments: 2 }).translate(0, 0, .043); ek(s); }
  else {
    if (tip === 'uzun') { plaka(.042, .235, -.042, .0075, .006); cep(-.075, .0078); } else { pul(.026, 0); pul(.0245, -.075, .008); cep(-.075, .0082); }
    const c = new THREE.CurvePath(), v = (a, b) => new V3(a, 0, b); c.add(new THREE.LineCurve3(v(0, .004), v(0, .038))); c.add(new THREE.QuadraticBezierCurve3(v(0, .038), v(0, .052), v(.014, .052))); c.add(new THREE.LineCurve3(v(.014, .052), v(.122, .052)));
    ek(new THREE.TubeGeometry(c, 60, .0088, 20)); ek(new THREE.SphereGeometry(.0088, 20, 12).scale(.35, 1, 1).translate(.122, 0, .052));
  }
  return kole[tip] = mergeGeometries(P);
}

// ------------------------------------------------------------ kurulum
/** E: { S, B, sahne, maxA, malzeme, isikSec, TL, yol, dokuM } uygulama.js'ten */
export function kapiKur(E) {
  const { S, B } = E, grup = new THREE.Group(), kur = {}, isina = new THREE.Raycaster(), H = matchMedia('(pointer: coarse)').matches ? 1024 : 2048; E.sahne.add(grup); S.durum.kapi = {}; const tanimlar = {};   // tanimlar: fotograftan gelen desenler
  const K = () => S.ev.kapilar || {}, model = m => MODEL.find(q => q.id === m), var_ = m => !!(model(m) || tanimlar[m]);
  const desen = (m, w, h) => model(m) ? model(m).f(w, h) : tanimlar[m]?.g ? olcekle(tanimlar[m], w, h) : [];
  const olcu = q => [q.w - 2 * BOSLUK, q.h - YAN - .003 - ALT];
  // ---- desen resimleri: ayni desen + ayni olcu bir kez cizilir
  const havuz = new Map();
  function desenDoku(m, lw, lh) {
    const k = [m, lw.toFixed(3), lh.toFixed(3)].join(), v = havuz.get(k); if (v) { havuz.delete(k); havuz.set(k, v); return v; }
    const d = dokular(desen(m, lw * 1000, lh * 1000), lw * 1000, lh * 1000, H), yap = (a, f) => { const t = new THREE.DataTexture(a, d.W, d.H, f); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = E.maxA; t.matrixAutoUpdate = false; t.matrix.set(1 / lw, 0, 0, 0, 1 / lh, 0, 0, 0, 1); t.needsUpdate = true; return t; };
    const y = { n: yap(d.n, THREE.RGBAFormat), a: yap(d.a, THREE.RedFormat) }; havuz.set(k, y); const kul = new Set(Object.values(kur).map(q => q.dk)); for (const [a, b] of havuz) { if (havuz.size <= 9) break; if (b !== y && !kul.has(b)) { b.n.dispose(); b.a.dispose(); havuz.delete(a); } } return y;
  }
  // ---- isik: eski kapinin ustunden noktalar (bir kez bulunur), renkleri her isik degisiminde okunur
  const nokta = {};
  function noktalar(id, q, D, L) {
    if (nokta[id]) return nokta[id]; const ag = (b, r) => (S.birim[`Kapi_${id}_${b}`]?.ag || []).filter(o => r.test(o.userData.asil)), ks = ag('Kasa', /^kasa_boya/), kn = ag('Kanat', /^kapi_(?!cita|wc_cita)/), { w, h, T } = q, ys = T - .03, [lw, lh] = olcu(q), y = OY + KT / 2, X = s => q.k * (BOSLUK + s), o3 = a => new V3(a[0], a[2], -a[1]), P = {};
    const at = (G, l, a, d) => { isina.set(o3(a).applyMatrix4(G.matrixWorld), o3(d).transformDirection(G.matrixWorld)); isina.far = 1.2; const v = isina.intersectObjects(l, false)[0]; return v?.uv1 ? { b: v.object.userData.b, u: v.uv1.x, v: v.uv1.y } : null; };
    const zk = j => .04 + j / 15 * (h - .02), zi = j => .04 + j / 15 * (h - .07), zl = j => .04 + j / 15 * (lh - .08), n = (b, f) => { P[b] = Array.from({ length: SAT }, (_, j) => Array.from({ length: BOLGE[b].n }, (_, i) => f(i, j))); };
    const xk = i => -.02 + i / 7 * (w + .04), yi = i => [-.012, -ys / 2, -ys + .012][i], sl = i => .04 + i / 7 * (lw - .08);
    n('hol', (i, j) => i % 7 && j < 15 ? null : at(D, ks, [xk(i), .5, zk(j)], [0, -1, 0])); n('oda', (i, j) => i % 7 && j < 15 ? null : at(D, ks, [xk(i), -T - .5, zk(j)], [0, 1, 0]));
    n('sol', (i, j) => at(D, ks, [w / 2, yi(i), zi(j)], [-1, 0, 0])); n('sag', (i, j) => at(D, ks, [w / 2, yi(i), zi(j)], [1, 0, 0])); n('ust', (i, j) => at(D, ks, [.02 + j / 15 * (w - .04), yi(i), h - .4], [0, 0, 1]));
    n('kh', (i, j) => at(L, kn, [X(sl(i)), y + .3, zl(j)], [0, -1, 0])); n('ko', (i, j) => at(L, kn, [X(sl(i)), y - .3, zl(j)], [0, 1, 0])); n('uc', (i, j) => at(L, kn, [X(lw + .3), y, zl(j)], [-q.k, 0, 0])); n('men', (i, j) => at(L, kn, [X(-.3), y, zl(j)], [q.k, 0, 0])); return nokta[id] = P;
  }
  const oku = new WeakMap(), piksel = t => { let o = oku.get(t); if (!o) { const c = document.createElement('canvas'); c.width = t.image.width; c.height = t.image.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(t.image, 0, 0); oku.set(t, o = { x, w: c.width, h: c.height }); } return o; }, lin = v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4;
  const renkAl = p => { if (!p) return null; const l = E.isikSec(S.lm[S.isik], p.b); if (!l?.t.image) return null; const o = piksel(l.t), d = o.x.getImageData(Math.max(0, Math.min(o.w - 3, Math.round(p.u * o.w - 1.5))), Math.max(0, Math.min(o.h - 3, Math.round((1 - p.v) * o.h - 1.5))), 3, 3).data, r = [0, 0, 0]; for (let i = 0; i < 36; i++) if (i % 4 < 3) r[i % 4] += lin(d[i]) / 9 * l.k * Math.PI; return r; };
  const kar = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
  function doldur(M, n) {   // bos noktalar komsudan
    const hep = M.flat().filter(Boolean), ort = hep.length ? hep.reduce((a, b) => a.map((v, i) => v + b[i] / hep.length), [0, 0, 0]) : [.4, .4, .4];
    for (const s of M) { if (!s.some(Boolean)) { for (let i = 0; i < n; i++) s[i] = null; continue; } for (let i = 0; i < n; i++) if (!s[i]) { let a = i, b = i; while (a >= 0 && !s[a]) a--; while (b < n && !(s[b] && !s[b].t)) b++; const v = a < 0 ? s[b] : b >= n ? s[a] : kar(s[a], s[b], (i - a) / (b - a)); s[i] = Object.assign([...v], { t: 1 }); } }
    M.forEach((s, j) => { if (!s[0]) { let a = j, b = j; while (a >= 0 && !M[a][0]) a--; while (b < M.length && !M[b][0]) b++; for (let i = 0; i < n; i++) s[i] = a < 0 ? M[b]?.[i] || ort : b >= M.length ? M[a][i] : M[a][i]; } }); return M;
  }
  function isikYaz(id) {
    const o = kur[id], P = o.nokta, a = o.lm.image.data, h16 = THREE.DataUtils.toHalfFloat, V = {}; for (const b in P) V[b] = doldur(P[b].map(s => s.map(renkAl)), BOLGE[b].n);
    { const q = K()[id], A = r => S.lamba?.[r] && S.ev.odalar[r]?.lambaOrt, a0 = A(q.oda[0]), a1 = A(q.oda[1]), ek = (b, x) => { if (x && V[b]) V[b] = V[b].map(s => s.map(v => v && v.map((c, i) => c + x[i] * Math.PI))); };   /* oda lambasi aciksa kapinin o yuzune ortalama lamba isigi */
      for (const b of ['hol', 'kh']) ek(b, a0); for (const b of ['oda', 'ko']) ek(b, a1); const ort = a0 && a1 ? a0.map((c, i) => (c + a1[i]) / 2) : (a0 || a1) && (a0 || a1).map(c => c / 2); for (const b of ['sol', 'sag', 'ust', 'uc', 'men']) ek(b, ort); }
    if (o.d.a) { const m = K()[id].k === 1 ? 0 : 7; V.oda = V.oda.map(s => s.map((v, i) => kar(v, s[7 - m], .6 * Math.abs(i - (7 - m)) / 7))); }   // eski kapi acik dururken mentese tarafina dusen golge
    if (o.d.a) for (const [b, c, f] of [['kh', 'hol', .94], ['ko', 'oda', .97]]) V[b] = V[b].map((s, j) => s.map((_, i) => kar(V[c][Math.min(14, j)][0], V[c][Math.min(14, j)][7], K()[id].k === 1 ? i / 7 : 1 - i / 7).map(v => v * f)));   // kapali kapi: iki yandaki kasanin isigi
    if (o.d.a) for (const [b, i] of [['sol', 0], ['sag', 7], ['ust', -1]]) V[b] = V[b].map((_, j) => [.93, .84, .7].map(f => (i < 0 ? kar(V.hol[14][0], V.hol[14][7], j / 15) : V.hol[Math.min(14, j)][i]).map(v => v * f)));
    V.dip = V.sol.map((s, j) => [kar(s[2], V.sag[j][2], .5).map(v => v * (o.d.a ? .04 : 1))]); if (o.d.a) for (const b of ['uc', 'men']) V[b] = V[b].map(s => s.map(v => v.map(q => q * .06)));   // kapaliyken aradaki bosluk karanlik
    for (const b in V) { const { x, n } = BOLGE[b]; for (let j = -1; j <= SAT; j++) for (let i = -1; i <= n; i++) { const v = V[b][Math.max(0, Math.min(SAT - 1, j))][Math.max(0, Math.min(n - 1, i))], q = ((j + 1) * GEN + x + i) * 4; for (let m = 0; m < 3; m++) a[q + m] = h16(Math.min(200, v[m])); a[q + 3] = 15360; } }
    o.lm.needsUpdate = true;
  }
  // desenin golgesi: isik resmi yonsuz, yon bilgisi odanin kupunden oranlanir
  function yonlu(m) { const f = m.onBeforeCompile; m.onBeforeCompile = sh => { f(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <lights_fragment_end>', `#if defined( USE_ENVMAP ) && defined( USE_NORMALMAP )
 { vec3 e1 = getIBLIrradiance( geometryNormal ), e0 = getIBLIrradiance( nonPerturbedNormal ); irradiance *= clamp( pow( dot( e1, vec3(.333) ) / max( dot( e0, vec3(.333) ), 1e-4 ), 1.35 ), .3, 2.2 ); }
#endif
#include <lights_fragment_end>`); }; m.customProgramCacheKey = () => 'kapi'; return m; }
  const eskiler = id => ['Kanat', 'Kasa'].flatMap(b => S.birim[`Kapi_${id}_${b}`]?.ag || []);
  function sok(id) { const o = kur[id]; if (!o) return; grup.remove(o.D); for (const a of o.ag) { S.yuzey.splice(S.yuzey.indexOf(a), 1); if (!a.userData.ortak) a.geometry.dispose(); a.material.dispose(); } o.lm.dispose(); delete kur[id]; }
  function koy(id) {   // S.durum.kapi[id] -> sahne
    const d = S.durum.kapi[id], q = K()[id]; sok(id); if (!q) return; const yeni = !!d && var_(d.m); eskiler(id).forEach(o => o.visible = !yeni); if (!yeni) return;
    const [lw, lh] = olcu(q), t = tanimlar[d.m], D = new THREE.Group(), L = new THREE.Group(), l = desen(d.m, lw * 1000, lh * 1000), ag = [], dk = desenDoku(d.m, lw, lh), lm = new THREE.DataTexture(new Uint16Array(GEN * YUK * 4), GEN, YUK, THREE.RGBAFormat, THREE.HalfFloatType); lm.magFilter = lm.minFilter = THREE.LinearFilter; lm.channel = 1;
    D.position.copy(B(...q.o)); D.rotation.y = q.r * RAD; L.position.set(q.k === 1 ? 0 : q.w, ALT, q.T + ML); L.rotation.y = -q.k * q.a * RAD; D.add(L); D.updateMatrixWorld(true); const P = noktalar(id, q, D, L); if (d.a) L.rotation.y = 0;
    const ekle = (g, m, oda, ust, ek) => { const o = new THREE.Mesh(g, m); if (!m.transparent && !m.vertexColors) { m.lightMap = lm; m.lightMapIntensity = 1; } m.envMap = S.prob[oda] || S.prob.hol || null; o.userData = { b: { birim: `Kapi_${id}_Yeni`, oda, tur: 'kapi' }, asil: 'kapi_yeni', anahtar: `Kapi_${id}_Yeni|`, ...ek }; o.receiveShadow = true; o.castShadow = !m.transparent; ust.add(o); ag.push(o); S.yuzey.push(o); return o; };
    const [hol, ic] = q.oda, foto = t?.foto, renk = d.r || RENK[0], kasaR = d.kr || (foto ? RENK[0] : renk), mal = r => E.malzeme('kapi_yeni', r), yuzM = () => { const m = yonlu(mal(renk)); m.normalMap = dk.n; m.normalScale.set(1, 1); m.aoMap = dk.a; if (foto) { const f = E.TL.load(foto); f.colorSpace = THREE.SRGBColorSpace; f.anisotropy = E.maxA; f.matrixAutoUpdate = false; f.matrix.set(1 / lw, 0, 0, 0, 1 / lh, 0, 0, 0, 1); m.map = f; m.color.set('#fff'); } return m; };
    const camlar = l.filter(c => c.t === 'cam' && c.p.length > 2), sin = (v, e) => Math.max(.02, Math.min(e - .02, v)), delik = camlar.map(c => c.p.map(([x, y]) => [sin(x / 1000, lw), sin(lh - y / 1000, lh)])), [kh, ko, kk] = kanatKur(q.k, lw, lh, delik), [ph, po] = kasaKur(q);
    ekle(kh, yuzM(), hol, L); ekle(ko, yuzM(), ic, L); ekle(kk, mal(foto ? { c: t.renk || '#e8e6e0', r: .45 } : renk), ic, L); ekle(ph, mal(kasaR), hol, D); ekle(po, mal(kasaR), ic, D);
    if (delik.length) { const c = camlar[0].f, s = new Yuzler(); for (const v of delik) { const p = v.map(a => new V2(...a)); for (const f of THREE.ShapeUtils.triangulateShape(p, [])) s.ucgen(...f.map(i => [q.k * (BOSLUK + p[i].x), OY + KT / 2, p[i].y]), [0, -1, 0], f.map(i => [p[i].x, p[i].y]), f.map(() => [0, 0])); } const m = E.malzeme(c === 'seffaf' ? 'cam' : 'cam_buzlu', { glass: 1, c: c === 'fume' ? '#6a6660' : '#e2e8e8', r: c === 'seffaf' ? .03 : .36 }); if (c === 'yivli') { m.normalMap = yiv(); m.normalScale = new V2(1, 1); } ekle(s.bitir(), m, ic, L); }
    // kol, kilit, mentese
    const kr = (KOLR[d.kc] || KOLR.krom)[1], KM = () => { const m = E.malzeme('kapi_kol', kr, true); m.vertexColors = true; return m; }, kg = kolKur(d.kt in kolAd ? d.kt : 'yuvarlak'), sabit = (g, b) => { const c = g.clone(), u = iv(b, (lw - KOLX - .04) / (lw - .08), (KOLY - ALT - .04) / (lh - .08)); c.setAttribute('uv1', new THREE.BufferAttribute(new Float32Array(c.attributes.position.count * 2).map((_, i) => u[i & 1]), 2)); return c; };
    if (d.kt !== 'yok') for (const [b, y, n, o] of [['kh', OY + KT, 1, hol], ['ko', OY, -1, ic]]) { const m = ekle(sabit(kg, b), KM(), o, L); m.matrixAutoUpdate = false; m.matrix.makeBasis(new V3(-q.k, 0, 0), new V3(0, 1, 0), new V3(0, 0, -n)).setPosition(q.k * (BOSLUK + lw - KOLX), KOLY - ALT, -y); }
    const mt = []; for (const z of [.2, lh / 2 + .12, lh - .2]) mt.push(new THREE.CylinderGeometry(.0068, .0068, .088, 20).translate(0, z, 0), new THREE.CylinderGeometry(.0045, .0068, .004, 20).translate(0, z + .046, 0), new THREE.BoxGeometry(.0022, .088, .03).translate(q.k * (BOSLUK - .0009), z, -.0205)); mt.push(new THREE.BoxGeometry(.0016, .22, .02).translate(q.k * (BOSLUK + lw), KOLY - ALT - .035, -(OY + KT / 2)));
    const mg = mergeGeometries(mt); mg.setAttribute('color', new THREE.BufferAttribute(new Float32Array(mg.attributes.position.count * 3).fill(1), 3)); ekle(sabit(mg, 'ko'), KM(), ic, L);
    kur[id] = { D, L, ag, lm, dk, nokta: P, d }; grup.add(D); D.updateMatrixWorld(true); isikYaz(id);
  }
  const yiv = () => yiv.t ||= (() => { const n = 64, a = new Uint8Array(n * 4); for (let i = 0; i < n; i++) { const t = (i + .5) / n * 2 - 1, L = Math.hypot(t * 1.1, 1); a.set([127.5 * (1 + t * 1.1 / L), 127.5, 127.5 * (1 + 1 / L), 255], i * 4); } const t = new THREE.DataTexture(a, n, 1); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / .018, 1); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = E.maxA; t.needsUpdate = true; return t; })();
  return {
    grup, kur, tanimlar, desen, olcu, var_,
    koy, hangi: o => { const m = /^Kapi_(\w+)_(Kanat|Kasa|Yeni)$/.exec(o?.userData.b?.birim || ''); return m && K()[m[1]] ? m[1] : null; },
    isik: () => { for (const id in kur) isikYaz(id); },
    durum: () => { const k = {}, t = {}; for (const [id, d] of Object.entries(S.durum.kapi)) { k[id] = d; if (tanimlar[d.m]) t[d.m] = tanimlar[d.m]; } return Object.keys(k).length ? { kapi: k, ...(Object.keys(t).length ? { kapiDes: t } : {}) } : {}; },
    durumKur: d => { for (const [k, t] of Object.entries(d.kapiDes || {})) tanimlar[k] ||= t; const eski = S.durum.kapi, y = {}; for (const [id, q] of Object.entries(d.kapi || {})) if (K()[id] && q && typeof q === 'object') y[id] = q; S.durum.kapi = y; for (const id of new Set([...Object.keys(eski), ...Object.keys(y)])) if (JSON.stringify(eski[id]) !== JSON.stringify(y[id])) koy(id); },
  };
}
export { RENK, KOLT, KOLR };
