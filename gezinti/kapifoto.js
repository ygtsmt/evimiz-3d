// Fotograftan kapi: fotografi okuyan parca (yayin/api/kapi.js, Claude) koseleri ve deseni piksel olarak verir; burada duzlestirilip desene cevrilir.
// Okuma kapaliysa ya da olmazsa: koseler elle isaretlenir, fotograf duzlestirilip kapinin yuzune kaplanir.
const KENAR = 1540;
export async function fotoAc(blob) {   // -> { c: canvas, w, h }
  const b = await createImageBitmap(blob), k = Math.min(KENAR / Math.max(b.width, b.height), 3), c = document.createElement('canvas'); c.width = Math.round(b.width * k); c.height = Math.round(b.height * k); const x = c.getContext('2d', { willReadFrequently: true }); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.imageSmoothingQuality = 'high'; x.drawImage(b, 0, 0, c.width, c.height); b.close(); return { c, w: c.width, h: c.height };
}
export async function fotoOku(f, taban) {   // taban: api adresi
  let q; try { q = await fetch(taban + 'api/kapi', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ resim: f.c.toDataURL('image/jpeg', .88).split(',')[1], w: f.w, h: f.h }), signal: AbortSignal.timeout(240000) }); } catch { throw Error('Fotoğrafı okuyan parçaya ulaşamadım. İnternetine bak.'); }
  const r = await q.json().catch(() => ({})); if (!q.ok) throw Object.assign(Error(r.hata || 'Fotoğrafı okuyamadım.'), { kapali: r.kapali }); return r;
}
// dort nokta (sol ust, sag ust, sag alt, sol alt) -> birim kare; geri: kareden fotografa
export function izdusum(K) {
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = K, a = x1 - x2, b = x3 - x2, c = x0 - x1 + x2 - x3, d = y1 - y2, e = y3 - y2, f = y0 - y1 + y2 - y3, n = a * e - b * d, g = (c * e - b * f) / n, h = (a * f - c * d) / n, A = [x1 - x0 + g * x1, x3 - x0 + h * x3, x0, y1 - y0 + g * y1, y3 - y0 + h * y3, y0, g, h, 1];
  const [p, q, r, s, t, u, v, w, z] = A, T = [t * z - u * w, r * w - q * z, q * u - r * t, u * v - s * z, p * z - r * v, r * s - p * u, s * w - t * v, q * v - p * w, p * t - q * s], uy = (M, X, Y) => { const k = M[6] * X + M[7] * Y + M[8]; return [(M[0] * X + M[1] * Y + M[2]) / k, (M[3] * X + M[4] * Y + M[5]) / k]; };
  return { kare: (X, Y) => uy(T, X, Y), foto: (u_, v_) => uy(A, u_, v_) };
}
const uz = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]), orta = l => [...l].sort((a, b) => a - b)[l.length >> 1];
function yolCoz(d) {   // SVG yolu (M L H V C Q Z, mutlak) -> cizgiler
  const L = []; let s = null, x = 0, y = 0; if (typeof d !== 'string' || d.length > 6000) return L;
  for (const m of d.matchAll(/([MLHVCQZ])([^MLHVCQZ]*)/gi)) {
    const n = (m[2].match(/-?\d*\.?\d+(?:e-?\d+)?/gi) || []).map(Number), t = m[1].toUpperCase(), git = (a, b) => { x = a; y = b; s?.p.push([a, b]); }; if (n.some(v => !Number.isFinite(v))) return [];
    if (t === 'M') { for (let i = 0; i + 1 < n.length; i += 2) { if (!i) L.push(s = { p: [], k: 0 }); git(n[i], n[i + 1]); } } else if (t === 'L') for (let i = 0; i + 1 < n.length; i += 2) git(n[i], n[i + 1]); else if (t === 'H') n.forEach(v => git(v, y)); else if (t === 'V') n.forEach(v => git(x, v));
    else if (t === 'C' || t === 'Q') { const a = t === 'C' ? 6 : 4; for (let i = 0; i + a <= n.length; i += a) { const [x0, y0] = [x, y], P = n.slice(i, i + a), N = 14; for (let j = 1; j <= N; j++) { const q = j / N, o = 1 - q; git(...[0, 1].map(e => t === 'C' ? o ** 3 * [x0, y0][e] + 3 * o * o * q * P[e] + 3 * o * q * q * P[2 + e] + q ** 3 * P[4 + e] : o * o * [x0, y0][e] + 2 * o * q * P[e] + q * q * P[2 + e])); } } }
    else if (t === 'Z' && s) s.k = 1;
  }
  return L.filter(q => q.p.length > 1);
}
const TIP = { gomme: ['dik', 'pah', 'klasik'], kanal: ['v', 'u'], cita: [''], cam: ['buzlu', 'seffaf', 'yivli', 'fume'] }, sin = (v, a, b) => Math.max(a, Math.min(b, v));
const Y = 2000, renkMi = (c, y) => /^#[0-9a-f]{6}$/i.test(c || '') ? c : y;
/** Okunan sonuc -> desen (kapi.js), ters: kol soldaysa cevrilir, x hep menteseden kilide gider */
export function desenYap(r) {
  const K = ['sol_ust', 'sag_ust', 'sag_alt', 'sol_alt'].map(k => [r.kanat[k].x, r.kanat[k].y]), T = izdusum(K), en = (uz(K[0], K[1]) + uz(K[3], K[2])) / 2, boy = (uz(K[0], K[3]) + uz(K[1], K[2])) / 2, g = Math.round(sin(en / boy * Y, 620, 1000)), ters = r.kol_tarafi === 'sol', l = []; if (!(boy > 40) || !(en > 15)) return null;
  for (const q of (r.parcalar || []).slice(0, 120)) {
    if (!TIP[q.tur]) continue; for (const s of yolCoz(q.yol)) {
      let p = s.p.map(([x, y]) => { const [u, v] = T.kare(x, y); return [(ters ? 1 - u : u) * g, v * Y]; }); if (p.some(([a, b]) => !(Math.abs(a) < g * 2 && Math.abs(b) < Y * 2))) continue;
      const k = s.k || q.tur === 'gomme' || q.tur === 'cam' ? 1 : 0; if (k && p.length > 3 && uz(p[0], p.at(-1)) < 6) p.pop(); if (k && p.length < 3) continue;
      l.push({ t: q.tur, f: TIP[q.tur].includes(q.kesit) ? q.kesit : TIP[q.tur][0], p, k, w: sin(+q.genislik || 8, 3, 60), z: sin(+q.derinlik || (q.tur === 'gomme' ? 9 : 4.5), 1.5, 14) });
    }
  }
  duzelt(l, g); for (const q of l) q.p = q.p.map(a => a.map(v => Math.round(v * 10) / 10));
  const kr = renkMi(r.renk, '#f1f0ec'); return { ad: String(r.ad || 'Fotoğraftaki kapı').slice(0, 40), g, y: Y, l, c: kr, ahsap: r.ahsap, kc: renkMi(r.kasa_renk, kr), kol: { kt: r.kol_tip, kc: r.kol_renk } };
}
// gozle olculen cizgiyi marangoz gibi duzelt: egik dogru dik olur, iki yandaki pay esitlenir, yakin kenarlar hizalanir
function duzelt(l, g) {
  const E = 9, dikKut = q => q.k && q.p.length === 4;
  for (const q of l) { const n = q.p.length, m = q.p.length > 8 ? 0 : q.k ? n : n - 1; for (let i = 0; i < m; i++) { const a = q.p[i], b = q.p[(i + 1) % n], dx = Math.abs(a[0] - b[0]), dy = Math.abs(a[1] - b[1]); if (dx > dy * 12) a[1] = b[1] = (a[1] + b[1]) / 2; else if (dy > dx * 12) a[0] = b[0] = (a[0] + b[0]) / 2; } }
  for (const q of l) if (dikKut(q)) { const X = q.p.map(a => a[0]).sort((a, b) => a - b), Z = q.p.map(a => a[1]).sort((a, b) => a - b), x0 = (X[0] + X[1]) / 2, x1 = (X[2] + X[3]) / 2, y0 = (Z[0] + Z[1]) / 2, y1 = (Z[2] + Z[3]) / 2; if (q.p.every(([a, b]) => Math.min(Math.abs(a - x0), Math.abs(a - x1)) < 30 && Math.min(Math.abs(b - y0), Math.abs(b - y1)) < 30)) q.p = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]; }
  const nok = e => l.flatMap(q => q.p.length > 8 ? [] : q.p.map(a => [a, e]));   // hizala: birbirine E mm'den yakin kenarlar ortak degere
  for (const e of [0, 1]) { const N = nok(e).sort((a, b) => a[0][e] - b[0][e]); for (let i = 0; i < N.length;) { let j = i + 1; while (j < N.length && N[j][0][e] - N[i][0][e] < E) j++; const o = orta(N.slice(i, j).map(a => a[0][e])); for (; i < j; i++) N[i][0][e] = o; } }
  const X = l.filter(q => q.t !== 'kanal' || q.k).flatMap(q => q.p.map(a => a[0])); if (X.length) { const a = Math.min(...X), b = g - Math.max(...X); if (Math.abs(a - b) < 26 && a > 0) { const o = (a + b) / 2, k = (g - 2 * o) / (g - a - b); for (const q of l) for (const p of q.p) if (p[0] > a - 1 && p[0] < g - b + 1) p[0] = o + (p[0] - a) * k; } }
  for (const q of l) if (q.t === 'kanal' && !q.k) for (const i of [0, q.p.length - 1]) { const a = q.p[i], c = q.p[i ? i - 1 : 1], son = [0, g, 0, Y], d = [a[0], g - a[0], a[1], Y - a[1]], m = d.indexOf(Math.min(...d)); if (d[m] < 22 && Math.abs(a[m >> 1] - c[m >> 1]) > 1) a[m >> 1] = son[m] + (m & 1 ? 20 : -20); }   // kenara varan cizgi disari kadar surer
}
/** Koseleri isaretli fotografi duz kapi yuzune cevirir (mentese solda) */
export function duzlestir(f, K, ters) {
  const T = izdusum(K), en = (uz(K[0], K[1]) + uz(K[3], K[2])) / 2, boy = (uz(K[0], K[3]) + uz(K[1], K[2])) / 2, g = Math.round(sin(en / boy * Y, 620, 1000)), H = 1200, W = Math.round(H * g / Y), c = document.createElement('canvas'); c.width = W; c.height = H; const x = c.getContext('2d'), d = x.createImageData(W, H), s = f.c.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, f.w, f.h).data;
  let R = 0, G = 0, B = 0; for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { let [X, Z] = T.foto((ters ? W - i - .5 : i + .5) / W, (j + .5) / H); X = sin(X - .5, 0, f.w - 1.001); Z = sin(Z - .5, 0, f.h - 1.001); const a = X | 0, b = Z | 0, u = X - a, v = Z - b, o = (b * f.w + a) * 4, q = (j * W + i) * 4; for (let m = 0; m < 3; m++) d.data[q + m] = (s[o + m] * (1 - u) + s[o + 4 + m] * u) * (1 - v) + (s[o + f.w * 4 + m] * (1 - u) + s[o + f.w * 4 + 4 + m] * u) * v; d.data[q + 3] = 255; R += d.data[q]; G += d.data[q + 1]; B += d.data[q + 2]; }
  // acik kapida golgeyi al: en parlak tonlar beyaza yaklasir
  const L = new Uint32Array(256); for (let i = 0; i < d.data.length; i += 16) L[Math.max(d.data[i], d.data[i + 1], d.data[i + 2])]++; let t = 0, p = 255; const n = d.data.length / 16; while (p > 0 && (t += L[p]) < n * .1) p--; const k = p > 150 ? Math.min(1.35, 240 / p) : 1; for (let i = 0; i < d.data.length; i++) if (i % 4 < 3) d.data[i] = Math.min(255, d.data[i] * k);
  x.putImageData(d, 0, 0); const N = W * H, h2 = v => Math.round(Math.min(255, v / N * k)).toString(16).padStart(2, '0'); let u = c.toDataURL('image/webp', .8); if (!u.startsWith('data:image/webp')) u = c.toDataURL('image/jpeg', .8); return { ad: 'Fotoğraf kaplı', foto: u, c: '#' + h2(R) + h2(G) + h2(B), renk: '#' + h2(R) + h2(G) + h2(B) };
}
