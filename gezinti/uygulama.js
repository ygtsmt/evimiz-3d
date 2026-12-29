import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { incele, kirp, ortRenk, hexLab, fark, hex, carpan } from './urunfoto.js';
import { PARCA, kalipKur, golgeDoku } from './kalip.js';
import { ortakKur } from './ortak.js';
import { kapiKur } from './kapi.js';
import { kapiPanelKur } from './kapipanel.js';
import { prizKur } from './priz.js';
import { dosemeKur } from './doseme.js';
import { dosemePanelKur, PIN } from './dosemepanel.js';

const $ = s => document.querySelector(s), D = 'data/', V3 = THREE.Vector3;
// WEB: internetteki surum (scripts/yayinla.py). Telefonda isik resimlerinin yarim boyu iner, ekran bellegine sigsin
const AYAR = document.documentElement.dataset, WEB = 'web' in AYAR, ORT = 'ortak' in AYAR ? ortakKur(AYAR.ortak) : null, ISIK = D + (WEB && matchMedia('(pointer: coarse)').matches ? 'isik_k/' : 'isik/');
const json = u => fetch(u + '?t=' + Date.now()).then(r => { if (!r.ok) throw Error(u); return r.json(); });
const cv = $('#c'), R = (() => {
  try { return new THREE.WebGLRenderer({ canvas: cv, antialias: true, preserveDrawingBuffer: true, powerPreference: 'high-performance' }); }
  catch (e) { $('#yukle .cubuk').hidden = true; $('#yukle p').textContent = /Chrome\//.test(navigator.userAgent) ? 'Tarayıcın 3D çizimi kapatmış. Adres çubuğuna chrome://restart yazıp Enter\'a bas, sekmelerin geri gelir. Sonra bu sayfayı yenile.' : 'Tarayıcın 3D çizimi kapatmış. Tarayıcıyı tamamen kapatıp yeniden aç, sonra bu sayfayı yenile.'; throw e; }
})();
R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.toneMapping = THREE.AgXToneMapping; R.toneMappingExposure = 1;
R.shadowMap.enabled = true; R.shadowMap.type = THREE.PCFSoftShadowMap;
const sahne = new THREE.Scene(), kam = new THREE.PerspectiveCamera(68, 1, .03, 80); kam.rotation.order = 'YXZ';
const maxA = R.capabilities.getMaxAnisotropy(), TL = new THREE.TextureLoader();
// Blender (x,y,z yukari) -> three (x, z, -y). GLB bunu zaten yapiyor.
const B = (x, y, z = 0) => new V3(x, z, -y);

let kapiP_ = null;
const S = { mal: {}, ev: null, kat: null, birim: {}, yuzey: [], isik: 'gunduz', lm: {}, lamba: {}, prob: {}, secili: null, gecmis: [], durum: { yuzey: {}, gizli: [], esya: [] } };
const dok = {};
function doku(u, renk) { if (u.startsWith('k:')) return DOS.doku(u, renk); const k = u + renk; if (!dok[k]) { const t = dok[k] = TL.load(u); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = maxA; if (renk) t.colorSpace = THREE.SRGBColorSpace; } return dok[k]; }
function dokuM(u, renk, w, h, rot = 0, off = [0, 0], ayna) {
  const t0 = doku(u, renk), t = t0.clone(); t0.klon?.add(t); if (ayna) t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; const c = Math.cos(rot * Math.PI / 180), s = Math.sin(rot * Math.PI / 180);
  t.matrixAutoUpdate = false; if (t0.klon) t.matrix.set(c / w, -s / w, (c * off[0] - s * off[1]) / w, s / h, c / h, (s * off[0] + c * off[1]) / h, 0, 0, 1); else t.matrix.set(c / w, -s / h, off[0] / w, s / w, c / h, off[1] / h, 0, 0, 1); return t;
}
// Isik haritasi = dolayli+dolaysiz isinim. Ortam kupu yalnizca yansima icin; yaygin kismi kapatilir, yansima karanlikta kisilir.
// odanin tavan lambasi: ayri pisirilmis katki (ev.json isik.lamba, oda_y / oda_e), lamba acikken isik haritasina eklenir
const SIYAH = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255]), 1, 1); SIYAH.needsUpdate = true;
function yama(m) {
  m.userData.lmL ||= { value: SIYAH }; m.userData.lmLk ||= { value: 0 };
  m.onBeforeCompile = sh => {
    sh.uniforms.lmL = m.userData.lmL; sh.uniforms.lmLk = m.userData.lmLk;
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D lmL;\nuniform float lmLk;').replace('#include <lights_fragment_maps>', THREE.ShaderChunk.lights_fragment_maps
      .replace('irradiance += lightMapIrradiance;', 'irradiance += lightMapIrradiance + texture2D( lmL, vLightMapUv ).rgb * lmLk;')
      .replace('iblIrradiance += getIBLIrradiance( geometryNormal );', '')
      .replace(/radiance \+= getIBLRadiance\(([^;]*)\);/g, 'radiance += getIBLRadiance($1) * kis;')
      .replace('#if defined( RE_IndirectDiffuse )', `float kis = 1.0;\n#ifdef USE_LIGHTMAP\n vec3 lmk = texture2D( lightMap, vLightMapUv ).rgb * lightMapIntensity + texture2D( lmL, vLightMapUv ).rgb * lmLk; kis = clamp( pow( dot( lmk, vec3(.333) ) * .9, .6 ), .08, 1.25 );\n#endif\n#if defined( RE_IndirectDiffuse )`));
  };
  m.customProgramCacheKey = () => 'ev'; return m;
}
// oda kapilarindaki cekic desenli cam: dosyasiz, kendini tekrar eden pul deseni (12 cm)
const pullu = () => pullu.t ||= (() => {
  const N = 256, G = 14, r = i => { const v = Math.sin(i * 127.1 + 311.7) * 43758.5453; return v - Math.floor(v); }, P = [], h = new Float32Array(N * N), d = new Uint8Array(N * N * 4), m = v => (v + N) % N;
  for (let j = 0; j < G; j++) for (let i = 0; i < G; i++) P.push([(i + .15 + .7 * r(j * G + i)) * N / G, (j + .15 + .7 * r(j * G + i + 999)) * N / G]);
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let e = 1e9; const ci = Math.floor(x * G / N), cj = Math.floor(y * G / N); for (let b = -1; b < 2; b++) for (let a = -1; a < 2; a++) { const q = P[((cj + b + G) % G) * G + (ci + a + G) % G]; let dx = Math.abs(q[0] - x), dy = Math.abs(q[1] - y); dx = Math.min(dx, N - dx); dy = Math.min(dy, N - dy); e = Math.min(e, dx * dx + dy * dy); } h[y * N + x] = e / (N / G) ** 2; }
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const a = (h[y * N + m(x - 1)] - h[y * N + m(x + 1)]) * 6, b = (h[m(y - 1) * N + x] - h[m(y + 1) * N + x]) * 6, l = Math.hypot(a, b, 1), i = (y * N + x) * 4; d[i] = 127.5 * (a / l + 1); d[i + 1] = 127.5 * (b / l + 1); d[i + 2] = 127.5 * (1 / l + 1); d[i + 3] = 255; }
  const t = new THREE.DataTexture(d, N, N); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / .12, 1 / .12); t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = maxA; t.needsUpdate = true; return t;
})();
// eklenen esya: yansima kupu pencereden gelen gunesi tam tasimaz; dagilan isigi odanin olculmus aydinligina getir
function yamaE(m, k) {
  if (!m.userData.dif) { const d = m.userData.dif = { value: k }; m.onBeforeCompile = sh => { sh.uniforms.dif = d; sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float dif;').replace('#include <lights_fragment_maps>', THREE.ShaderChunk.lights_fragment_maps.replace('getIBLIrradiance( geometryNormal )', 'getIBLIrradiance( geometryNormal ) * dif')); }; m.customProgramCacheKey = () => 'esya'; m.needsUpdate = true; }
  m.userData.dif.value = k;
}
function malzeme(ad, tanim, esya) {
  const p = tanim || S.mal[ad] || { c: '#cccccc', r: .5 };
  if (p.tul) return new THREE.MeshPhysicalMaterial({ color: p.c, roughness: 1, transparent: true, opacity: .55, side: THREE.DoubleSide, depthWrite: false });
  if (p.glass) return new THREE.MeshPhysicalMaterial({ ...(/^cam_(cekic|buzlu)$/.test(ad) ? { normalMap: pullu(), normalScale: new THREE.Vector2(.9, .9) } : {}), color: p.r > .1 ? p.c : '#ffffff', roughness: Math.max(p.r, .02), metalness: 0, transparent: true, opacity: p.r > .1 ? .72 : .13, envMapIntensity: 1.1, side: THREE.DoubleSide, depthWrite: false });
  const m = new THREE.MeshPhysicalMaterial({ roughness: p.r ?? .5, metalness: p.m || 0, clearcoat: p.cc || 0, clearcoatRoughness: .1 });
  if (p.d) {
    m.map = dokuM(yol(p.d), true, p.w, p.h, p.rot, p.off, p.ayna);
    if (p.n) { m.normalMap = dokuM(yol(p.n), false, p.w, p.h, p.rot, p.off); m.normalScale.setScalar(p.ns ?? .6); }
    if (p.rm) m.roughnessMap = dokuM(yol(p.rm), false, p.w, p.h, p.rot, p.off);
    if (p.c) m.color.set(p.c);
  } else m.color.set(p.c);
  if (p.sh) { m.sheen = p.sh * .5; m.sheenRoughness = .4; m.sheenColor.set(p.c).lerp(new THREE.Color('#fff'), .12); }
  if (p.e) { m.emissive.set(p.c); m.userData.isima = p.e; }
  return esya ? m : yama(m);
}
const yol = u => u.startsWith('k:') ? u : u.includes('/') ? D + u : D + 'tex/' + u;

// ------------------------------------------------------------ yukleme
const yuz = p => $('#yukle i').style.width = p + '%';
// internet surumunun kucultulmus modeli (scripts/yayinla.py model) -> glb
function modelCoz(b) {
  const dv = new DataView(b), n = dv.getUint32(0, true), N = dv.getUint32(4, true), j = JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, n))), u = new Uint8Array(b), H = new TextEncoder().encode(JSON.stringify(j)), J = (H.length + 3) & ~3, g = new ArrayBuffer(28 + J + N), w = new DataView(g), at = 28 + J; let o = 8 + n;
  [0x46546C67, 2, g.byteLength, J, 0x4E4F534A].forEach((v, i) => w.setUint32(i * 4, v, true)); new Uint8Array(g, 20, J).fill(32).set(H); w.setUint32(20 + J, N, true); w.setUint32(24 + J, 0x004E4942, true);
  for (const a of j.accessors) { const c = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[a.type], m = a.count, k = a.x || 1, T = new ({ 5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array }[a.componentType])(g, at + (j.bufferViews[a.bufferView].byteOffset || 0) + (a.byteOffset || 0), m * c); for (let i = 0; i < c; i++, o += 4 * m) for (let q = 0, s = 0; q < m; q++) { const z = u[o + q] | u[o + m + q] << 8 | u[o + 2 * m + q] << 16 | u[o + 3 * m + q] << 24; s += (z >>> 1) ^ -(z & 1); T[q * c + i] = s * k; } }
  return g;
}
// zayif baglantida bir dosya kopunca butun ev acilmamazlik etmesin
const inatla = async (f, n = 3) => { for (let i = 0; ; i++) try { return await f(); } catch (e) { if (i >= n) throw e; await new Promise(c => setTimeout(c, 800 * (i + 1))); } };
async function glbGz(u, ilerle) {
  const r = await fetch(u); if (!r.ok) throw Error(u); const n = +r.headers.get('Content-Length') || 0; let k = 0; const say = new TransformStream({ transform(c, t) { k += c.length; if (n) ilerle(Math.min(1, k / n)); t.enqueue(c); } });
  return new GLTFLoader().parseAsync(modelCoz(await new Response(r.body.pipeThrough(say).pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()), D);
}
async function basla() {
  [S.mal, S.ev, S.kat] = await Promise.all(['malzeme', 'ev', 'katalog'].map(a => inatla(() => json(`${D}${a}.json`)))); yuz(12);
  const g = WEB ? await inatla(() => glbGz(D + 'ev.bin', k => yuz(12 + 50 * k))) : await new GLTFLoader().loadAsync(D + 'ev.glb', e => e.total && yuz(12 + 50 * e.loaded / e.total)); yuz(64);
  await isikYukle('gunduz'); for (const r of S.ev.yenileme?.lamba_acik || []) S.lamba[r] = true; if (Object.keys(S.lamba).length && S.ev.isik?.lamba) await isikYukle('lamba');   /* penceresiz yerlerde lamba acik baslar */ try { S.gok = await TL.loadAsync(D + 'gok.jpg'); S.gok.colorSpace = THREE.SRGBColorSpace; S.gok.mapping = THREE.EquirectangularReflectionMapping; } catch { } yuz(86);
  g.scene.updateMatrixWorld(true);
  g.scene.traverse(o => {
    if (!o.isMesh) return;
    const u = bul(o), ad = o.material.name; o.userData.b = u;
    for (const k of ['uv', 'uv1']) { const a = o.geometry.attributes[k]; if (a && !a.ters) { for (let i = 0; i < a.count; i++) a.setY(i, 1 - a.getY(i)); a.ters = 1; } }
    o.material = u.birim === 'Duvar_dis' ? new THREE.MeshBasicMaterial({ color: '#8f8a82' }) : malzeme(ad, null, u.tur === 'isik'); o.material.name = ad; o.userData.asil = ad; o.userData.anahtar = u.birim + '|' + ad;
    (S.birim[u.birim] ||= { oda: u.oda, tur: u.tur, ag: [], ad: u.birim }).ag.push(o); S.yuzey.push(o); o.receiveShadow = true; o.castShadow = ['duvar', 'zemin', 'tavan', 'kiris'].includes(u.tur); if (ad === 'mirror') aynaYap(o);
  });
  sahne.add(g.scene); S.kok = g.scene; try { magnetKur(); } catch (e) { console.warn('magnet', e); }
  yururKur(); odaMenusu(); isikUygula(); tadilatKur(); if (!S.ev.isik?.gece) $('#gun').hidden = true; git(S.ev.baslangic || 'hol'); await dokuBekle(S.kok, 300); probKur(); yuz(97);
  await Promise.all([kendiYukle(), DOS.yukle()]); try { const k = localStorage.getItem('ev3d'); await durumKur(k ? JSON.parse(k) : yeniHal()); /* ilk acilis: yenilenmis ev */ } catch { }
  yuz(100); R.setAnimationLoop(dongu); setTimeout(() => { $('#yukle').style.opacity = 0; setTimeout(() => $('#yukle').remove(), 700); }, 250);
  setTimeout(() => $('#ipucu').style.opacity = 0, 14000);
  window.EV = { PRIZ, lambaDegis, prizPanel, S, bosMu, yurunur, enYakin, odaBul, git, kam, R, sahne, dongu, isikDegis, durumKur, esyaKoy, uygula, gizle, kucukResim, ekle, sec, topla, yuzeyPanel, koy, esyaG, KAPI, kapiP, kapiBak, DOS, dosP }; document.body.dataset.hazir = 1;
}
// eve ozel sus: ev.json "magnet" [{birim, resim, p:[x,y,z], yon:[x,y], cap, egim}]; birimin yuzune yapisir, birim kaldirilinca onunla gider
// logo rengi ton esleme sonrasi carpilir: isik ve golge odadan gelir, marka rengi solmaz
function logoMal(t) {
  const m = yama(new THREE.MeshPhysicalMaterial({ map: t, roughness: .5, clearcoat: .3, clearcoatRoughness: .2 })), f = m.onBeforeCompile;
  m.onBeforeCompile = sh => { f(sh); sh.fragmentShader = sh.fragmentShader.replace('#include <map_fragment>', 'vec3 logoR = texture2D( map, vMapUv ).rgb;').replace('#include <tonemapping_fragment>', '#include <tonemapping_fragment>\n gl_FragColor.rgb *= logoR;'); };
  m.customProgramCacheKey = () => 'logo'; return m;
}
function magnetKur() {
  S.magnet = (S.ev.magnet || []).filter(q => S.birim[q.birim]).map(q => {
    const r = q.cap / 2, n = new V3(q.yon[0], 0, -q.yon[1]).normalize(), ag = S.birim[q.birim].ag, k = new THREE.Group(), v = new THREE.Raycaster(B(...q.p).addScaledVector(n, .3), n.clone().negate(), 0, .6).intersectObjects(ag, false)[0];
    const g = new THREE.LatheGeometry([[r - .0004, 0], [r, .0008], [r, .0024], [r - .0005, .0033], [r - .0016, .0039], [r - .004, .0042], [r * .5, .0046], [0, .0047]].map(a => new THREE.Vector2(...a)), 96).rotateX(Math.PI / 2), p = g.attributes.position, uv = g.attributes.uv; for (let i = 0; i < p.count; i++) uv.setXY(i, .5 + p.getX(i) / r * .49, .5 + p.getY(i) / r * .49);
    if (v?.uv1) g.setAttribute('uv1', new THREE.BufferAttribute(new Float32Array(p.count * 2).map((_, i) => i & 1 ? v.uv1.y : v.uv1.x), 2));   // birimin o noktadaki isigini alir
    const t = TL.load(yol(q.resim)); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = maxA; const m = new THREE.Mesh(g, logoMal(t)), c = document.createElement('canvas'), x = c.getContext('2d'); c.width = c.height = 128;
    const h = x.createRadialGradient(64, 64, 48, 64, 64, 63); h.addColorStop(0, 'rgba(0,0,0,.42)'); h.addColorStop(.4, 'rgba(0,0,0,.16)'); h.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = h; x.fillRect(0, 0, 128, 128); const s = new THREE.Mesh(new THREE.PlaneGeometry(q.cap * 1.24, q.cap * 1.24), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2 })); s.position.set(0, -.0022, .0004); s.renderOrder = 2;
    k.position.copy(v ? v.point : B(...q.p)); k.quaternion.setFromUnitVectors(new V3(0, 0, 1), n); m.rotation.z = (q.egim || 0) * Math.PI / 180; k.add(s, m); sahne.add(k); for (const o of [s, m]) { o.userData.b = ag[0].userData.b; o.userData.asil = 'magnet'; o.raycast = () => { }; ag.push(o); } m.userData.anahtar = q.birim + '|magnet'; S.yuzey.push(m); return k;
  });
}
function bul(o) { for (let p = o; p; p = p.parent) if (p.userData && p.userData.birim) return p.userData; return { birim: o.name, oda: '', tur: 'esya' }; }
const L_ = {}; let isikNo = 0;
async function isikYukle(mod) {
  const L = S.lm[mod] ||= {};
  await (L_[mod] ||= Promise.all(Object.entries(S.ev.isik[mod] || {}).map(async ([k, v]) => { const t = await inatla(() => TL.loadAsync(ISIK + v.f)); t.colorSpace = THREE.SRGBColorSpace; t.channel = 1; t.anisotropy = 4; L[k] = { t, k: v.k }; })).catch(e => { delete L_[mod]; throw e; }));
}
// eski esya kaldirildiysa o odanin 'bos' isigina gec (duvarda dolap golgesi kalmasin)
const bosMu = oda => { const e = S.ev.sokul?.[oda]; if (!e) return false; let t = 0, g = 0; for (const [b, a] of Object.entries(e)) { t += a; if (S.durum.gizli.includes(b)) g += a; } return g > Math.min(1, t * .5); };   // buyukce tek bir esya bile (1 m2 yuzey) kalksa bos oda isigi: yoksa dolabin golgesi duvarda kara leke kalir. Musluk, askilik gibi ufaklar degistirmez
const isikSec = (L, b) => (b.lm && (b.lm.endsWith('_y') || S.ev.sokul?.[b.oda] && !(b.birim in S.ev.sokul[b.oda])) && bosMu(b.oda) && L[b.lm + '_b']) || L[b.lm];
const GECE = new THREE.DataTexture(new Uint8Array([9, 11, 18, 255]), 1, 1); GECE.colorSpace = THREE.SRGBColorSpace; GECE.mapping = THREE.EquirectangularReflectionMapping; GECE.needsUpdate = true;
let bosDurum = '', bosBekle;
function bosDenetle() { clearTimeout(bosBekle); bosBekle = setTimeout(() => { const d = Object.keys(S.ev.sokul || {}).filter(bosMu).join(); if (d !== bosDurum) { bosDurum = d; isikUygula(); probKur(); } }, 60); }
const isimaG = o => o.material.userData.isima ? (S.lamba[o.userData.b?.oda] ? 3 : S.isik === 'gece' ? 6 : .3) : 0;   /* lamba camı: acikken parlar */
const ortDoku = {}, ortLamba = r => { const v = S.ev.odalar[r]?.lambaOrt; if (!v) return null; return ortDoku[r] ||= (() => { const t = new THREE.DataTexture(new Float32Array([...v, 1]), 1, 1, THREE.RGBAFormat, THREE.FloatType); t.needsUpdate = true; return t; })(); };   /* eski parcalarin (_t) kendi lamba isigi pisirilmedi: odanin ortalamasi, yoksa lamba yanarken simsiyah kaliyorlar */
function lambaUygula(o) {   // o yuzeyin odasinin lambasi aciksa ayri pisirilmis lamba isigi eklenir (yalniz o odanin yuzeyleri)
  const m = o.material, u = m.userData; if (!u.lmL) return; const b = o.userData.b || {}, l = S.lm.lamba && b.lm && isikSec(S.lm.lamba, b), ac = l && S.lamba[b.lm.split('_')[0]];   /* esyasi sokulmus odada lamba isigi da esyasiz (_b) */
  const od = b.lm?.split('_')[0], t = !l && S.lm.lamba && b.lm?.endsWith('_t') && S.lamba[od] && ortLamba(od);
  u.lmL.value = ac ? l.t : t || SIYAH; u.lmLk.value = ac ? l.k * Math.PI : t ? Math.PI : 0;
}
async function lambaDegis(oda) {   // lambaya tiklayinca o odanin lambasi acilir/kapanir (oturumluk, kayda yazilmaz)
  if (!S.ev.isik?.lamba) return; await isikYukle('lamba'); const ac = !S.lamba[oda]; for (const r of (S.ev.yenileme?.lamba_grup || []).find(g => g.includes(oda)) || [oda]) S.lamba[r] = ac;   /* giris ve koridor tek mekan: birlikte */ isikUygula(); clearTimeout(lambaDegis.b); lambaDegis.b = setTimeout(probKur, 250);
}
function isikUygula() {
  const L = S.lm[S.isik];
  for (const o of S.yuzey) { const m = o.material, l = isikSec(L, o.userData.b); if (o.userData.asil === 'glass_clear' && m.color) { const c = m.userData.c0 ||= m.color.clone(); S.isik === 'gece' ? m.color.set(0) : m.color.copy(c); } if (m.transparent || !m.isMeshPhysicalMaterial) continue; if (l && o.geometry.attributes.uv1) { m.lightMap = l.t; m.lightMapIntensity = l.k * Math.PI; } m.emissiveIntensity = isimaG(o); lambaUygula(o); m.needsUpdate = true; }
  KAPI.isik();
  sahne.background = ustten ? new THREE.Color(S.isik === 'gece' ? '#070a12' : '#b9cfe4') : S.isik === 'gece' ? GECE : (S.gok || new THREE.Color('#b9cfe4')); R.toneMappingExposure = hedefPoz();
}
async function isikDegis(m) { if (!S.ev.isik?.[m]) return; const no = ++isikNo; await isikYukle(m); if (no !== isikNo) return; S.isik = m; isikUygula(); for (const [q, L] of Object.entries(S.lm)) if (q !== m) for (const l of Object.values(L)) l.t.dispose(); /* ekran bellegini bosalt */ probKur(); $('#gun').textContent = m === 'gece' ? 'Gece' : 'Gündüz'; }

// her oda icin yansima kupu (parlak fayans, parke, metal) ve eklenen esyanin isigi
const pm = new THREE.PMREMGenerator(R);
function probKur() {
  const rt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType }), cc = new THREE.CubeCamera(.05, 40, rt), tm = R.toneMapping, eg = esyaG.visible; esyaG.visible = false; R.toneMapping = THREE.NoToneMapping; const ar = sahne.background, tv = ustten ? S.yuzey.filter(o => !o.visible && !S.durum.gizli.includes(o.userData.b.birim)) : []; tv.forEach(o => o.visible = true); if (ustten) sahne.background = S.isik === 'gece' ? GECE : S.gok || ar;
  const env = {}, yeni = [];
  // tek mekan sayilan odalar (giris + koridor) tek kup paylasir: ayri kupler zeminin yansimasinda sinirda ton cizgisi birakiyordu
  const G = S.ev.yenileme?.lamba_grup || [], grup = id => G.find(g => g.includes(id) && g.every(r => S.ev.odalar[r])) || [id];
  // lambasi sonuk odanin kupu butun lambalar sonukken cekilir: komsunun yanan lambasi karanliga alismis gozle fayansta gri yama gibi parliyordu
  const lam = S.lamba; let sonuk = false; const lamba = k => { if (k === sonuk) return; sonuk = k; S.lamba = k ? {} : lam; for (const o of S.yuzey) { if (o.material.isMeshPhysicalMaterial) o.material.emissiveIntensity = isimaG(o); lambaUygula(o); } KAPI.isik(); };
  for (const id of Object.keys(S.ev.odalar)) { if (env[id]) continue; const g = grup(id); lamba(!g.some(r => lam[r])); const x = g.reduce((t, r) => t + S.ev.odalar[r].m[0], 0) / g.length, y = g.reduce((t, r) => t + S.ev.odalar[r].m[1], 0) / g.length; cc.position.copy(B(x, y, 1.35)); cc.update(R, sahne); const h = pm.fromCubemap(rt.texture); yeni.push(h); for (const r of g) env[r] = h.texture; }
  lamba(false);
  R.toneMapping = tm; esyaG.visible = eg; tv.forEach(o => o.visible = false); sahne.background = ar; rt.dispose(); S.prob = env;
  for (const o of S.yuzey) if (o.material.isMeshPhysicalMaterial) { o.material.envMap = env[o.userData.b.oda] || env.hol; o.material.envMapIntensity = 1; o.material.needsUpdate = true; }
  for (const e of esyaG.children) esyaIsik(e); (S.probH || []).forEach(h => h.dispose()); S.probH = yeni;
}

// gercek ayna: aynanin arkasindan bakan ikinci kamera; yalniz kameranin odasindaki ayna yenilenir
const aynaK = new THREE.PerspectiveCamera(), aynaM = new WeakMap(), AYNA = matchMedia('(pointer: coarse)').matches ? 512 : 1024; let aynaIc = false;
function aynaYap(o) {
  const var_ = aynaM.get(o); if (var_) { o.material = var_.m; return; }
  const g = o.geometry; g.computeBoundingBox(); const rt = new THREE.WebGLRenderTarget(AYNA, AYNA, { type: THREE.HalfFloatType, samples: 4 }), M = new THREE.Matrix4().set(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0), n = new V3(), c = new V3(), w = new V3(), v = new V3(), t = new V3(), pl = new THREE.Plane(), q = new THREE.Vector4(), cp = new THREE.Vector4(), s = g.boundingBox.getSize(new V3()), ek = ['x', 'y', 'z'].reduce((a, b) => s[a] < s[b] ? a : b); let dolu = false;
  const m = new THREE.ShaderMaterial({ uniforms: { d: { value: rt.texture }, M: { value: M } }, vertexShader: 'uniform mat4 M; varying vec4 u; void main(){ u = M * vec4(position, 1.); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: `uniform sampler2D d; varying vec4 u; void main(){ gl_FragColor = vec4(u.w > 0. ? texture2D(d, u.xy / u.w).rgb * .93 : vec3(.5), 1.);
#include <tonemapping_fragment>
#include <colorspace_fragment>
}` });
  aynaM.set(o, { m, rt }); o.material = m;
  o.onBeforeRender = (R_, sc, ka) => {
    if (aynaIc || ka !== kam || o.material !== m) return; g.boundingBox.getCenter(c); o.localToWorld(c); w.setFromMatrixPosition(kam.matrixWorld); n.set(0, 0, 0)[ek] = 1; n.transformDirection(o.matrixWorld); v.subVectors(c, w); if (v.dot(n) > 0) n.negate(); c.addScaledVector(n, s[ek] / 2); const od = odaBul(c.x + n.x * .1, -c.z - n.z * .1); if (dolu && od && od !== odaBul(w.x, -w.z) && w.distanceTo(c) > 3.5) return; dolu = true;
    v.reflect(n).negate().add(c); t.set(0, 0, -1).applyQuaternion(kam.quaternion).add(w); t.subVectors(c, t).reflect(n).negate().add(c); aynaK.position.copy(v); aynaK.up.set(0, 1, 0).applyQuaternion(kam.quaternion).reflect(n); aynaK.lookAt(t); aynaK.near = kam.near; aynaK.far = kam.far; aynaK.updateMatrixWorld(); aynaK.projectionMatrix.copy(kam.projectionMatrix);
    M.set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1).multiply(aynaK.projectionMatrix).multiply(aynaK.matrixWorldInverse).multiply(o.matrixWorld);
    pl.setFromNormalAndCoplanarPoint(n, c).applyMatrix4(aynaK.matrixWorldInverse); cp.set(pl.normal.x, pl.normal.y, pl.normal.z, pl.constant); const p = aynaK.projectionMatrix.elements; q.set((Math.sign(cp.x) + p[8]) / p[0], (Math.sign(cp.y) + p[9]) / p[5], -1, (1 + p[10]) / p[14]); cp.multiplyScalar(2 / cp.dot(q)); p[2] = cp.x; p[6] = cp.y; p[10] = cp.z + 1; p[14] = cp.w;
    const h = halka.visible, tm = R.toneMapping, e = R.getRenderTarget(); aynaIc = true; o.visible = halka.visible = false; R.toneMapping = THREE.NoToneMapping; R.setRenderTarget(rt); R.clear(); try { R.render(sahne, aynaK); } finally { R.setRenderTarget(e); R.toneMapping = tm; o.visible = true; halka.visible = h; aynaIc = false; }
  };
}

// ------------------------------------------------------------ yurume
const hedefPoz = () => { const r = S.pozOda || S.ev.baslangic, z = S.ev.odalar[r]?.pz; return (S.ev.poz?.[S.isik] ?? 1) * (ustten ? S.isik === 'gece' ? 1.6 : 2.2 : (S.lamba[r] && z?.lamba) || z?.[S.isik] || 1); };   /* lamba acikken goz daha az acilir */
let yaw = 0, pit = 0, goz = 1.62, tus = {}, hiz = new V3(), joy = [0, 0], ustten = false, ucus = null;
const icinde = (h, x, y) => { let c = false; for (let i = 0, j = h.length - 1; i < h.length; j = i++) { const [a, b] = h[i], [d, e] = h[j]; if ((b > y) !== (e > y) && x < (d - a) * (y - b) / (e - b) + a) c = !c; } return c; };
const yurunur = (x, y) => S.yuru.some(p => icinde(p[0], x, y) && !p.slice(1).some(h => icinde(h, x, y))) && !(S.ev.engel || []).some(e => { const k = e.k; return x > k[0] - .14 && x < k[2] + .14 && y > k[1] - .14 && y < k[3] + .14 && !S.durum.gizli.includes(e.b); });
function yururKur() { S.yuru = S.ev.yuru; }
const odaBul = (x, y) => Object.keys(S.ev.odalar).find(k => icinde(S.ev.odalar[k].p, x, y));
const odaYakin = (x, y) => { for (const r of [.05, .15, .3, .5]) for (let i = 0; i < 8; i++) { const o = odaBul(x + Math.cos(i * Math.PI / 4) * r, y + Math.sin(i * Math.PI / 4) * r); if (o) return o; } };   // tam duvar cizgisindeki nokta (pencere ortasi)
// yurunur en yakin nokta (esyanin icinde ya da duvara yapisik kalinmasin)
function enYakin(x, y) { if (yurunur(x, y)) return [x, y]; const o = odaBul(x, y); for (let r = .06; r < 2; r += .06) for (let i = 0; i < 24; i++) { const a = i * Math.PI / 12, X = x + Math.cos(a) * r, Y = y + Math.sin(a) * r; if (yurunur(X, Y) && (!o || odaBul(X, Y) === o)) return [X, Y]; } return null; }
function git(id) { const o = S.ev.odalar[id]; if (!o) return; if (ustten) usttenAc(); cv._w = 0; let g = o.g || [o.m[0], o.m[1], 0]; const yk = enYakin(g[0], g[1]); if (yk) g = [...yk, ...g.slice(2)]; kam.position.copy(B(g[0], g[1], goz)); yaw = -g[2] * Math.PI / 180; pit = g[3] ?? -.08; kam.rotation.set(pit, yaw, 0); odaIs(id); S.pozOda = id; R.toneMappingExposure = hedefPoz(); }
function odaMenusu() { for (const [id, o] of Object.entries(S.ev.odalar)) { const b = document.createElement('button'); b.textContent = o.ad; b.dataset.o = id; b.onclick = () => git(id); $('#odalar').append(b); } }
const odaIs = id => document.querySelectorAll('#odalar button').forEach(b => b.classList.toggle('on', b.dataset.o === id));
let son = performance.now();
function dongu() {
  const t = performance.now(), dt = Math.min((t - son) / 1000, .05); son = t; boyut();
  if (!ustten) {
    const f = (tus.w || tus.arrowup ? 1 : 0) - (tus.s || tus.arrowdown ? 1 : 0) - joy[1], s = (tus.d || tus.arrowright ? 1 : 0) - (tus.a || tus.arrowleft ? 1 : 0) + joy[0];
    const h = new V3(s, 0, -f); if (h.length() > 1) h.normalize(); h.multiplyScalar(tus.shift ? 3 : 1.55).applyAxisAngle(new V3(0, 1, 0), yaw);
    hiz.lerp(h, 1 - Math.exp(-10 * dt)); const p = kam.position, nx = p.x + hiz.x * dt, nz = p.z + hiz.z * dt;
    if (hiz.lengthSq() > .01 && !yurunur(p.x, -p.z)) { const q = enYakin(p.x, -p.z); if (q) { p.x = q[0]; p.z = -q[1]; } }
    if (yurunur(nx, -nz)) { p.x = nx; p.z = nz; } else if (yurunur(nx, -p.z)) p.x = nx; else if (yurunur(p.x, -nz)) p.z = nz;
    p.y += (goz - p.y) * Math.min(1, dt * 8); kam.rotation.set(pit, yaw, 0);
    if (hiz.lengthSq() > .01) odaIs(odaBul(p.x, -p.z));
  }
  if (!ustten) S.pozOda = odaBul(kam.position.x, -kam.position.z) || S.pozOda; R.toneMappingExposure += (hedefPoz() - R.toneMappingExposure) * Math.min(1, dt * 2.5);
  ciz();
}
// ustten bakista tek poz var: gunduz los odalari kendi pozlari oraninda ac, cizimden sonra geri al
function ciz() {
  const z = S.ev.odalar, s = z.salon?.pz?.[S.isik], l = [], ac = (m, a, o) => { const g = z[o]?.pz?.[S.isik] / s; if (g > 1) { l.push([m, a, m[a]]); m[a] *= g; } };
  if (ustten) { for (const o of S.yuzey) if (o.material.isMeshPhysicalMaterial) ac(o.material, 'lightMapIntensity', o.userData.b.oda); for (const k of esyaG.children) k.traverse(o => { if (o.isMesh && o.material.envMap) ac(o.material, 'envMapIntensity', odaBul(k.position.x, -k.position.z)); }); }
  R.render(sahne, kam); for (const [m, a, v] of l.reverse()) m[a] = v;
}
function boyut() { const w = innerWidth, h = innerHeight; if (cv._w !== w || cv._h !== h) { cv._w = w; cv._h = h; R.setSize(w, h, false); kam.aspect = w / h; kam.fov = w < h ? 78 : 62; kam.setViewOffset(w, h, 0, 0, w, h); cv._s = 0; }
  const k = w <= 760 ? S.secili || S.yz : null; if (!bas && cv._s !== k) { cv._s = k; const o = kam.view.offsetY; let y = 0; if (k) { kam.updateMatrixWorld(); const q = (k.isVector3 ? k.clone() : halka.box.getCenter(new V3())).project(kam), m = (1 - q.y) / 2 * h; y = q.z > 1 ? 0 : m > h * .15 && m < h * .34 ? o : Math.round(Math.max(0, Math.min(h * .35, m + o - h * .28))); } kam.setViewOffset(w, h, 0, y, w, h); } }   // telefonda panel alt yariyi kaplar: secili esya / dokunulan yuzey panelin ustunde kalsin
function usttenAc() {
  ustten = !ustten; cv._w = 0; $('#ustten').classList.toggle('on', ustten); isikUygula();
  for (const o of S.yuzey) if (['tavan', 'kiris'].includes(o.userData.b.tur) || /Tavan|Kartonpiyer/.test(o.userData.b.birim)) o.visible = !ustten && !S.durum.gizli.includes(o.userData.b.birim);
  if (ustten) { usttenAc.e = [kam.position.clone(), yaw, pit]; const c = S.ev.merkez, d = innerWidth < innerHeight ? 22 : 13.5; kam.position.copy(B(c[0], c[1] - d * .42, d)); kam.lookAt(B(c[0], c[1], 0)); }
  else { kam.position.copy(usttenAc.e[0]); yaw = usttenAc.e[1]; pit = usttenAc.e[2]; kam.rotation.set(pit, yaw, 0); }
}

// ------------------------------------------------------------ secme, surukleme
const ray = new THREE.Raycaster(), fare = new THREE.Vector2(); let bas = null, tasi = null;
const isin = e => { kam.updateMatrixWorld(); fare.set(e.clientX / innerWidth * 2 - 1, 1 - e.clientY / innerHeight * 2); ray.setFromCamera(fare, kam); };
// ekran karti baglami duserse (cok sekme, uyku) bos ekran kalmasin: durum zaten kayitli, sayfayi bir kez yenile
cv.addEventListener('webglcontextlost', e => { e.preventDefault(); let s = 0; try { s = +sessionStorage.getItem('ev3d-yenile') || 0; sessionStorage.setItem('ev3d-yenile', Date.now()); } catch { } clearTimeout(cv._k); if (Date.now() - s > 30000) cv._k = setTimeout(() => location.reload(), 5000); else { let y = $('#yukle'); if (!y) document.body.append(y = el('div', { id: 'yukle' }, el('p'))); y.style.cssText = 'opacity:1;display:grid'; y.querySelector('p').textContent = 'Ekran kartı yetişemedi. Diğer sekmeleri kapatıp sayfayı yenile.'; } });
cv.addEventListener('webglcontextrestored', () => { clearTimeout(cv._k); if (document.body.dataset.hazir) $('#yukle')?.remove(); isikUygula(); probKur(); for (const k of esyaG.children) if (k.userData.lamba) k.userData.lamba.shadow.needsUpdate = true; });
const vur = () => ray.intersectObjects([...S.yuzey.filter(o => o.visible), ...esyaG.children], true)[0];
// surukleme: yerdeki esya zeminde, asili esya duvarda kayar; ikisi de goz onundeki duvardan oteye gecemez
const evde = (x, y) => odaBul(x, y) || S.yuru.some(p => icinde(p[0], x, y));
const asiliMi = k => { const D_ = k.userData; return !D_.u.tavan && !D_.u.ustune && !!(D_.u.yuk || (D_.zs || 0) > .3 || kok(D_.u).startsWith('perde')); };
function duvarVur() { const o = ray.ray.origin, d = ray.ray.direction, l = Math.hypot(d.x, d.z); if (l < .05) return null; let a = 0; while (a < 16 && evde(o.x + d.x / l * (a + .05), -(o.z + d.z / l * (a + .05)))) a += .05; let b = a + .05; for (let i = 0; i < 6; i++) { const m = (a + b) / 2; evde(o.x + d.x / l * m, -(o.z + d.z / l * m)) ? a = m : b = m; } return new V3(o.x + d.x / l * a, o.y + d.y / l * a, o.z + d.z / l * a); }
function zeminVur(yy = 0) { const o = ray.ray.origin, d = ray.ray.direction; if (ustten) { const t = (yy - o.y) / d.y; return t > 0 ? new V3(o.x + d.x * t, yy, o.z + d.z * t) : null; } const l = Math.hypot(d.x, d.z), son = d.y < -.01 ? (yy - o.y) / d.y * l : 16; if (l < .02) return null; let a = 0; while (a + .04 < son && evde(o.x + d.x / l * (a + .04), -(o.z + d.z / l * (a + .04)))) a += .04; if (a + .04 >= son) a = son; return new V3(o.x + d.x / l * a, yy, o.z + d.z / l * a); }
function tasiBasla(k, v, e) {
  const p = k.position, t = { k, as: asiliMi(k) && !ustten, x: p.x, z: p.z, h: k.userData.zs || 0, ust: ustundeki(k).map(o => [o, o.position.x - p.x, o.position.z - p.z]) };
  if (t.as) { t.w = duvarVur(); if (!t.w) t.as = false; }
  if (!t.as) { const q = new V3(p.x, k.userData.u.ustune ? p.y : 0, p.z).project(kam); if (q.z < 1 && Math.abs(q.x) < 3 && q.y > -4 && !ustten) t.f = [q.x - fare.x, q.y - fare.y]; else t.d = v.point.clone().sub(p).setY(0); t.v = v.point.y; }   // tutulan nokta degil, esyanin yere bastigi nokta suruklenir
  return t;
}
function tasiYap(t) {
  if (t.as) { const q = duvarVur(); if (!q) return; const D_ = t.k.userData; if (!kok(D_.u).startsWith('perde')) { let z = t.h + q.y - t.w.y; if (D_.u.yuk && D_.u.yuk < .5) z = t.h; else if (D_.u.yuk && Math.abs(z - D_.u.yuk) < .05) z = D_.u.yuk; D_.z = Math.max(0, z); } koy(t.k, q.x + (t.x - t.w.x) * +(Math.abs(q.z - t.w.z) < .01), -(q.z + (t.z - t.w.z) * +(Math.abs(q.x - t.w.x) < .01))); return; }
  if (t.f) { fare.x += t.f[0]; fare.y += t.f[1]; ray.setFromCamera(fare, kam);
    if (t.k.userData.u.ustune) { const D_ = t.k.userData, v = ray.intersectObjects(ustHedef(t.k), true)[0], h = v?.point, e = v && (esyaKok(v.object) || v.object.userData.b?.tur === 'esya'); if (e && h.y > .25 && h.y < 2.2 && !ustOlmaz(v.object)) { const o = ray.ray.direction, l = Math.hypot(o.x, o.z) || 1, u = ustMu(v), x = h.x + (u ? 0 : o.x / l * .12), y = -(h.z + (u ? 0 : o.z / l * .12)); if (odaBul(x, y)) { D_.z = undefined; D_.zs = 0; if (u) D_.ip = h.y; koy(t.k, x, y); delete D_.ip; return; } } D_.zs = 0; }
    const q = zeminVur(); if (q) koy(t.k, q.x, -q.z); return; }
  const q = zeminVur(t.v); if (q) { q.sub(t.d); if (evde(q.x, -q.z)) koy(t.k, q.x, -q.z); }
}
const esyaKok = o => { while (o && o.parent !== esyaG) o = o.parent; return o; };
cv.addEventListener('pointerdown', e => {
  if (bas && bas.id !== e.pointerId && !e.isPrimary || e.button || e.ctrlKey) return; tasi = null;
  cv.setPointerCapture(e.pointerId); bas = { id: e.pointerId, x: e.clientX, y: e.clientY, yaw, pit, t: Date.now(), k: 0 }; isin(e);
  let v = vur(), k = v && esyaKok(v.object); const sk = S.secili; if (!k && sk && !sk.userData.u.takim && !ustten && (asiliMi(sk) || Math.max(...sk.userData.b.toArray()) < 1)) { const q = ray.ray.intersectBox(halka.box, new V3()); if (q && (!v || q.distanceTo(ray.ray.origin) < v.distance + .02)) { k = sk; v = { point: q, object: sk }; } }   // acik raf gibi ici bos esya kutusundan da tutulur
  if (k && !k.userData.u.takim) { sec(k, v.object.userData.par); gecmisEkle.b = JSON.stringify(topla()); tasi = tasiBasla(k, v, e); }
});
cv.addEventListener('pointermove', e => {
  if (!bas || e.pointerId !== bas.id) return; const dx = e.clientX - bas.x, dy = e.clientY - bas.y; bas.k = Math.max(bas.k, Math.hypot(dx, dy));
  if (tasi) { if (bas.k > 4) { document.body.classList.add('tasi'); isin(e); tasiYap(tasi); for (const [o, x, z] of tasi.ust) { o.position.x = tasi.k.position.x + x; o.position.z = tasi.k.position.z + z; } } return; }
  if (ustten) return; const k = 2.2 / innerHeight * (e.pointerType === 'touch' ? 1.5 : 1); yaw = bas.yaw + dx * k; pit = Math.max(-1.4, Math.min(1.4, bas.pit + dy * k));
});
cv.addEventListener('touchend', e => e.cancelable && e.preventDefault(), { passive: false });   // telefonda ayni dokunus yeni acilan paneldeki dugmeye de basmasin
for (const t of ['pointerup', 'pointercancel']) addEventListener(t, e => { if (!bas || e.pointerId !== bas.id) return; document.body.classList.remove('tasi'); const b = bas; bas = null; if (tasi) { const t = tasi; tasi = null; if (b.k > 4) { cv._s = 0; for (const [o] of t.ust) { koy(o, o.position.x, -o.position.z); esyaIsik(o); } esyaIsik(t.k); S.gecmis.push(gecmisEkle.b); $('#geri').disabled = false; kaydet(); } return; } if (e.type === 'pointerup' && b.k < 5 && Date.now() - b.t < 500 && e.target === cv) { isin(e); const v = vur(); if (v) { const k = esyaKok(v.object); if (k) sec(k, v.object.userData.par); else if (v.object.userData.b.birim === 'Duvar_dis') kapat(); else if (v.object.userData.b.tur === 'isik') { sec(null); lambaDegis(v.object.userData.b.oda); } else if (v.object.userData.b.tur === 'priz') { sec(null); prizPanel(v.object.userData.priz); } else { sec(null); const kp = KAPI.hangi(v.object); if (kp) kapiP().ac(kp); else yuzeyPanel(v.object); S.yz = v.point; } } } });
addEventListener('keydown', e => { if (e.target.matches('input,textarea,select') || e.metaKey || e.ctrlKey) return; tus[e.key.toLowerCase()] = 1; if (S.secili && !$('#panel .dip')) { if (e.key === 'q') dondur(15); if (e.key === 'e') dondur(-15); if (['Delete', 'Backspace'].includes(e.key)) sil(); } if (e.key === 'Escape') kapat(); });
addEventListener('keyup', e => tus[e.key.toLowerCase()] = 0); addEventListener('blur', () => tus = {});
cv.addEventListener('wheel', e => { e.preventDefault(); if (ustten) { isin(e); const q = zeminVur(), k = 1 + e.deltaY * .0006, y = kam.position.y * k; if (q && y > 4 && y < 26) kam.position.sub(q).multiplyScalar(k).add(q); } else { kam.fov = Math.max(28, Math.min(85, kam.fov + e.deltaY * .03)); kam.updateProjectionMatrix(); } }, { passive: false });
if (matchMedia('(pointer:coarse)').matches) { const j = $('#joy'), i = j.firstElementChild; j.hidden = false; const h = e => { const r = j.getBoundingClientRect(); let x = (e.clientX - r.left) / 56 - 1, y = (e.clientY - r.top) / 56 - 1, l = Math.hypot(x, y); if (l > 1) { x /= l; y /= l; } joy = [x, y]; i.style.transform = `translate(${x * 34}px,${y * 34}px)`; }; j.onpointerdown = e => { j.setPointerCapture(e.pointerId); h(e); }; j.onpointermove = e => e.buttons && h(e); j.onpointerup = j.onpointercancel = () => { joy = [0, 0]; i.style.transform = ''; }; }

// ------------------------------------------------------------ panel
function panel(b, el) { $('#panel').classList.remove('genis'); const yeni = $('#panel').hidden || $('#panel h2').textContent !== b; $('#panel').hidden = false; $('#panel h2').textContent = b; $('#panel .ic').replaceChildren(...el.filter(Boolean)); if (yeni) $('#panel .ic').scrollTop = 0; }
$('#panel').addEventListener('wheel', () => { const a = document.activeElement; if (a?.type === 'number') a.blur(); }, { passive: true, capture: true });   // kaydirirken olcu degismesin
function kapat() { $('#panel').hidden = true; sec(null); }
$('#panel .kapat').onclick = kapat; $('#panel').addEventListener('click', e => { if (ekle.s && !e.target.closest('.kapat')) e.stopPropagation(); }, true);   // cift tik ikinci esyayi ekleyip kumasi degistirmesin
const el = (t, p = {}, ...c) => { const e = Object.assign(document.createElement(t), p); e.append(...c); return e; };
const TUR = { zemin: 'Zemin', duvar: 'Duvar', tavan: 'Tavan', kiris: 'Kiriş', kapi: 'Kapı' };
const TRK = { Ust: 'Üst', Alt: 'Alt', Cekmeceli: 'Çekmeceli', Bati: 'Batı', Acik: 'Açık', Tac: 'Taç', Isik: 'Işık', Bandi: 'Bandı', Buzdolabi: 'Buzdolabı', Ustu: 'Üstü', Bosluk: 'Boşluk', Boslugu: 'Boşluğu', Supurgeligi: 'Süpürgeliği', Supurgelik: 'Süpürgelik', Bataryasi: 'Bataryası', Dogramasi: 'Doğraması', Dogalgaz: 'Doğalgaz', Hatti: 'Hattı', Kiris: 'Kiriş', Kor: 'Kör', Kose: 'Köşe', Citalari: 'Çıtaları', Duvari: 'Duvarı', Civisi: 'Çivisi', Sigorta: 'Sigorta', Kutusu: 'Kutusu', Raflari: 'Rafları', Baglantisi: 'Bağlantısı', Dus: 'Duş', Askisi: 'Askısı', Suzgeci: 'Süzgeci', Kagitlik: 'Kağıtlık', Muslugu: 'Musluğu', Havalandirma: 'Havalandırma', Vanasi: 'Vanası', Tasi: 'Taşı', Kapi: 'Kapı', Giris: 'Giriş', Celik: 'Çelik', Kasa: 'Kasası', Kanat: 'Kanadı', Esik: 'Eşiği', Gecis: 'Geçiş', Citasi: 'Çıtası', Yeni: '', Kartonpiyer: 'Kartonpiyer', Askilik: 'Askılık', Izleri: 'İzleri', Kapagi: 'Kapağı', Siva: 'Sıva', Oda1: 'Balkonlu oda', Oda2: 'Orta oda', Oda3: 'Giriş odası', Dogu: 'Doğu', Kablolar: 'Kablolar', Ocak: 'Ocak', Boru: 'Boru', Sabunluk: 'Sabunluk', isik: 'ışık', mutfak: 'Mutfak', Aydinlik: 'Aydınlık', Alcak: 'Alçak', Bulasik: 'Bulaşık', Govde: 'Gövde', Camli: 'Camlı', Sarkit: 'Sarkıt', Gobegi: 'Göbeği', Civileri: 'Çivileri', Guney: 'Güney', oda1: 'Balkonlu oda', oda2: 'Orta oda', oda3: 'Giriş odası', salon: 'Salon', hol: 'Giriş', koridor: 'Koridor', banyo: 'Banyo', wc: 'Tuvalet', E: 'Doğu', N: 'Kuzey' };
const guzel = s => { const t = s.split('_').map(x => TRK[x] ?? x).join(' ').replace(/\s+/g, ' ').trim(); return t[0].toLocaleUpperCase('tr') + t.slice(1); };
const ISLAK = ['mutfak', 'banyo', 'wc'], KATNOT = 'Marka seçenekleri resmi kataloglardan alındı (ad, kod, ebat). Ekrandaki renk ve doku yaklaşıktır, almadan önce gerçek numuneye bakın.'; let kapsamSon = {};
function yuzeyPanel(o) {
  if ((S.mal[o.userData.asil]?.glass || o.userData.asil === 'cam_gece') && /Pencere|Kapi|Dograma/.test(o.userData.b.birim)) o = S.birim[o.userData.b.birim].ag.find(a => /^(dograma|mutfak_maun|ahsap_vernik|boya_kiremit|kapi_mese|kapi_wc|pvc_antrasit)/.test(a.userData.asil)) || o;
  const u = o.userData.b, k = o.userData.anahtar, oda = S.ev.odalar[u.oda]?.ad || '', sinif = u.tur === 'zemin' ? 'zemin' : ['duvar', 'kiris'].includes(u.tur) ? 'duvar' : u.tur === 'tavan' ? 'boya' : 'dolap';
  const ek = /Pencere|Dograma|Balkon_Kapisi/.test(u.birim) && !/Denizlik|Kose_Profili|Esik/.test(u.birim) ? 'dograma' : u.tur === 'kapi' && /_(Kanat|Kasa)$/.test(u.birim) ? 'kapi' : null, sec1 = S.kat.malzeme.filter(m => m.sinif.includes(sinif) || ek && m.sinif.includes(ek)), su = S.durum.yuzey[k];   /* dograma: pencere renkleri, kapi: kapi renkleri (marka katalogu) */
  const ks = u.tur === 'zemin' || u.tur === 'tavan' ? ['bu', 'ev'] : ['bu', 'oda', 'ev'], kadi = { bu: ['zemin', 'tavan'].includes(u.tur) ? 'Bu oda' : u.tur === 'duvar' ? 'Bu bölüm' : 'Sadece bu', oda: 'Bu oda', ev: 'Bütün ev' };
  let kapsam = kapsamSon[u.tur] || (u.tur === 'duvar' ? 'oda' : 'bu'); if (!ks.includes(kapsam)) kapsam = ks[0]; const uyg = t => { gecmisEkle(); for (const a of hedef(o, kapsam)) uygula(a, t); kaydet(); const y = $('#panel .ic').scrollTop; yuzeyPanel(o); $('#panel .ic').scrollTop = y; };
  const kart = m => el('button', { className: 'kart' + (su && su.id === m.id ? ' on' : ''), onclick: () => uyg(m), title: [m.marka, m.ad, m.alt].filter(Boolean).join(' · ') }, el('i', { style: m.d ? `background-image:url(${yol(m.d)});${m.c ? `background-color:${m.c};background-blend-mode:multiply` : ''}` : `background:${m.c}` }), el('span', { textContent: m.ad }), m.alt ? el('small', { textContent: m.alt }) : '');
  const grup = {}; [...sec1.filter(m => m.marka), ...sec1.filter(m => !m.marka)].forEach(m => (grup[m.marka ? m.grup : (sec1.some(q => q.marka) ? 'Genel · ' : '') + m.grup] ||= []).push(m));   /* once gercek marka katalogu, sonra genel secenekler */
  const renk = el('input', { type: 'color', value: su?.c || '#e9e8e6', onchange: e => uyg({ id: 'renk' + e.target.value, ad: 'Boya', c: e.target.value, r: sinif === 'dolap' ? .3 : .6 }) });
  panel(`${oda}${oda && TUR[u.tur] ? ' · ' : ''}${TUR[u.tur] || (oda ? ' · ' : '') + (oda && guzel(u.birim).split(oda).join('').replace(/\s+/g, ' ').trim().replace(/^./, h => h.toLocaleUpperCase('tr')) || guzel(u.birim))}`, [
    ...(TUR[u.tur] ? [] : [el('div', { className: 'sat' }, el('button', { textContent: 'Bunu kaldır', onclick: () => { gecmisEkle(); gizle(u.birim, true); kaydet(); kapat(); } }))]),
    el('h3', { textContent: 'Nereye uygulansın?' }), el('div', { className: 'sekme' }, ...ks.map(q => el('button', { className: q === kapsam ? 'on' : '', textContent: kadi[q], onclick: () => { kapsamSon[u.tur] = q; yuzeyPanel(o); } }))), ...dosP().parca(o, kapsam, sinif, uyg),
    ...Object.entries(grup).flatMap(([g, l], i, h) => [el('h3', { textContent: g }), el('div', { className: 'izg' }, ...l.map(kart)), ...(l[0].marka && !h[i + 1]?.[1][0].marka ? [el('p', { className: 'not', textContent: KATNOT })] : [])]),   /* uyari: son marka grubunun altinda */
    el('h3', { textContent: 'Kendi rengin' }), el('div', { className: 'sat' }, el('label', {}, 'Boya rengi seç', renk)),
    su && el('div', { className: 'sat' }, el('button', { textContent: 'İlk haline döndür', onclick: () => { gecmisEkle(); for (const a of hedef(o, kapsam)) uygula(a, null); kaydet(); yuzeyPanel(o); } }))]);
}
// fotograftan doseme (doseme.js, dosemepanel.js)
const dosP = () => dosP.p ||= dosemePanelKur({ S, DOS, panel, el, taban: 'ortak' in AYAR ? AYAR.ortak : null, gecmisEkle, kaydet, uygula, hedef: (o, k) => hedef(o, k), oda: () => odaBul(kam.position.x, -kam.position.z) || S.pozOda || 'salon', git: o => { if (!ustten) git(o); }, yuzeyPanel });
// kapi paneli (kapipanel.js). kapiBak: kapinin onune gec; hangi taraf daha genisse oradan bakilir
const kapiP = () => kapiP_ ||= kapiPanelKur({ S, KAPI, panel, el, yol, gecmisEkle, kaydet, taban: 'ortak' in AYAR ? AYAR.ortak : null, prob: () => { clearTimeout(kapiP.b); kapiP.b = setTimeout(async () => { await dokuBekle(KAPI.grup); probKur(); }, 300); }, bak: kapiBak, eskiBoya: id => yuzeyPanel(S.birim[`Kapi_${id}_Kanat`].ag.find(o => /^kapi_(mese|wc_kirmizi)/.test(o.userData.asil))),
  enYakin: () => Object.entries(S.ev.kapilar).map(([k, q]) => [Math.hypot(q.o[0] - kam.position.x, q.o[1] + kam.position.z), k]).sort((a, b) => a[0] - b[0])[0][1] });
// priz ve anahtar paneli (priz.js): marka · seri basliklari, renkler; once 'Butun ev'
let prizKapsam = 'ev';
function prizPanel(ad) {
  const q = (S.ev.prizler || []).find(x => x.ad === ad); if (!q) return; const su = PRIZ.secim(ad), BIC = { kare: 'köşeli', yuvarlak: 'yumuşak köşeli', ince: 'ince çerçeve' }, TIP = { priz: 'Priz', anahtar: 'Anahtar', tv: 'TV prizi', data: 'İnternet prizi', kor: 'Kör kapak' }, oda = S.ev.odalar[q.oda]?.ad || '';
  const sec = (sr, r) => { gecmisEkle(); const v = { s: sr.id, r: r.id }; if (prizKapsam === 'ev') { S.durum.priz = v; S.durum.prizTek = {}; } else S.durum.prizTek = { ...S.durum.prizTek, [ad]: v }; PRIZ.kur(); kaydet(); const y = $('#panel .ic').scrollTop; prizPanel(ad); $('#panel .ic').scrollTop = y; };
  panel(`${oda}${oda ? ' · ' : ''}${TIP[q.tip] || 'Priz'}`, [
    el('h3', { textContent: 'Nereye uygulansın?' }), el('div', { className: 'sekme' }, ...[['ev', 'Bütün ev'], ['bu', 'Sadece bu']].map(([k, a]) => el('button', { className: prizKapsam === k ? 'on' : '', textContent: a, onclick: () => { prizKapsam = k; prizPanel(ad); } }))),
    ...PRIZ.seriler().flatMap(sr => [el('h3', { textContent: `${sr.marka} · ${sr.seri}` }), el('p', { className: 'not', style: 'margin:-4px 0 8px', textContent: `Çerçeve: ${BIC[sr.cerceve] || sr.cerceve}${sr.tahmin ? ' (biçim tahmini)' : ''}` }),
      el('div', { className: 'izg renk' }, ...sr.renkler.map(r => el('button', { className: 'kart' + (su.s?.id === sr.id && su.r?.id === r.id ? ' on' : ''), title: [sr.marka, sr.seri, r.ad, r.kod].filter(Boolean).join(' · '), onclick: () => sec(sr, r) }, el('i', { style: `background:${r.c}` }), el('span', { textContent: r.ad }), sr.marka === 'Genel' ? '' : el('small', { textContent: r.kod ? 'kod ' + r.kod : 'kod belirtilmemiş' }))))]),
    el('p', { className: 'not', textContent: 'Seri ve renkler markaların resmi sitelerinden. Ekrandaki renk ve çerçeve biçimi yaklaşıktır, almadan önce gerçek numuneye bakın.' })]);
}
const RAD_ = Math.PI / 180;
function kapiBak(id) {
  if (ustten) usttenAc(); const q = S.ev.kapilar[id], r = q.r * Math.PI / 180, X = [Math.cos(r), Math.sin(r)], n = [-X[1], X[0]], m = [0, 1].map(i => q.o[i] + X[i] * q.w / 2), at = t => [0, 1].map(i => m[i] + n[i] * t); let e = null;
  for (const [y, t0] of [[-1, q.T], [1, 0]]) for (let t = .7; t <= 2.5; t += .1) { const p = at(y * (t0 + t)); if (!yurunur(...p) || (odaBul(...p) || q.oda[+(y < 0)]) !== q.oda[+(y < 0)]) { if (t > 1) break; continue; } if (!e || t > e.t + .25 * (y > 0)) e = { t, p }; }
  if (!e) return; const [x, y] = e.p; kam.position.copy(B(x, y, goz)); yaw = Math.atan2(x - m[0], m[1] - y) - (innerWidth > 760 ? Math.atan(166 / innerWidth * 2 * Math.tan(kam.fov * RAD_ / 2) * kam.aspect) : 0); pit = -Math.atan((goz - 1.02) / e.t) * .9; kam.rotation.set(pit, yaw, 0); const o = odaBul(x, y); odaIs(o); S.pozOda = o || S.pozOda; R.toneMappingExposure = hedefPoz(); S.yz = B(m[0], m[1], 1.1); cv._s = 0;
}
const soy = o => o.userData.asil.replace(/^kapi_(mese|cita|wc)_.*/, 'kapi_ahsap');   // her kapinin ahsabi ayri malzeme: hepsi ayni soydan
const hedef = (o, kapsam) => {
  const u = o.userData.b, dv = ['duvar', 'kiris'].includes(u.tur), isl = ISLAK.includes(u.oda); if (kapsam === 'bu') return S.yuzey.filter(a => a === o || dv && a.userData.b.oda === u.oda && a.userData.asil === o.userData.asil && /_Kapama_/.test(a.userData.b.birim + u.birim) || !dv && (a.userData.b.birim === u.birim && soy(a) === soy(o) || u.tur === 'zemin' && a.userData.b.tur === 'zemin' && (a.userData.b.oda === u.oda || [u.oda, a.userData.b.oda].every(q => q === 'hol' || q === 'koridor'))));   /* giris ve koridor tek zemin */
  return S.yuzey.filter(a => { const b = a.userData.b; if (kapsam === 'oda' && b.oda !== u.oda) return false; if (dv) return ['duvar', 'kiris'].includes(b.tur) && ISLAK.includes(b.oda) === isl && a.userData.asil !== 'reveal' || a === o; if (['zemin', 'tavan'].includes(u.tur)) return b.tur === u.tur && (u.tur === 'tavan' || (['banyo', 'wc'].includes(b.oda) === ['banyo', 'wc'].includes(u.oda))); return soy(a) === soy(o) && b.tur === u.tur; });
};
// duvar alt, bordur ve ust diye ayri parcalardir ve her birinin deseni kendi dibinden baslar; yeni kaplama yerden tavana tek sira gitsin
function dikKay(o) {
  if (o.userData.dk !== undefined) return o.userData.dk; const u = o.geometry.attributes.uv, q = o.geometry.attributes.position, v = new V3(); let a = 9, b = -9; if (o.userData.b.tur === 'duvar' && u) for (let i = 0; i < u.count; i++) { const d = u.getY(i) - v.fromBufferAttribute(q, i).applyMatrix4(o.matrixWorld).y; a = Math.min(a, d); b = Math.max(b, d); }
  return o.userData.dk = b - a < .004 && b > -9 && Math.abs(a) > .004 ? [0, -(a + b) / 2] : null;
}
function uygula(o, t) {
  if (o.userData.b.birim === 'Duvar_dis') return; const eski = o.material, tb0 = t || taban(o), tb = tb0?.d && /(Pencere|Balkon_Kapisi|Dograma).*_Yeni$/.test(o.userData.b.birim) ? { ...tb0, rot: 0 } : tb0;   /* yeni dograma profilleri boyuna surulu: damar profil boyunca */ if (!tb && aynaM.has(o)) aynaYap(o); else { const kay = tb?.d && !tb.off && dikKay(o); o.material = malzeme(tb ? tb.id : o.userData.asil, kay ? { ...tb, off: kay } : tb); o.material.name = o.userData.asil; }
  if (t) S.durum.yuzey[o.userData.anahtar] = t; else delete S.durum.yuzey[o.userData.anahtar];
  const l = isikSec(S.lm[S.isik], o.userData.b); if (o.material.userData.isima) o.material.emissiveIntensity = isimaG(o); if (l && o.material.isMeshPhysicalMaterial && !o.material.transparent) { o.material.lightMap = l.t; o.material.lightMapIntensity = l.k * Math.PI; lambaUygula(o); } if (o.material.isMeshPhysicalMaterial) o.material.envMap = S.prob[o.userData.b.oda] || S.prob.hol; eski.dispose(); clearTimeout(uygula.b); uygula.b = setTimeout(async () => { await dokuBekle(S.kok); probKur(); }, 300);
}
function gizle(b, g) { const u = S.birim[b]; if (!u) return; const ic = g && kutuAl(b), us = g ? esyaG.children.filter(o => o.userData.u.ustune && o.userData.z == null && o.userData.zs > .2 && o.position.x > ic.x0 && o.position.x < ic.x1 && -o.position.z > ic.y0 && -o.position.z < ic.y1) : []; setTimeout(() => us.forEach(o => { if (o.parent) { o.userData.zs = 0; koy(o, o.position.x, -o.position.z); kaydet(); } })); u.ag.forEach(o => o.visible = !g && tadGor(b)); S.durum.gizli = S.durum.gizli.filter(x => x !== b); if (g) S.durum.gizli.push(b); bosDenetle(); }
// yenileme (ev.json 'yenileme'): durum.yeni = 1 ise yeni supurgelik, kartonpiyer, esikler gorunur, eskileri saklanir; parke tabandir ('Ilk haline dondur' parkeye doner)
function YEN() { return S.ev?.yenileme || null; }
function tadGor(b) { const y = YEN(); if (!y) return true; y.yS ||= new Set(y.yeni); y.eS ||= new Set(y.eski); return y.yS.has(b) ? !!S.durum.yeni : y.eS.has(b) ? !S.durum.yeni : true; }
function tadilatKur() { PRIZ.gorunur(S.durum.yeni); const y = YEN(); if (!y) return; for (const b of [...y.yeni, ...y.eski]) S.birim[b]?.ag.forEach(o => o.visible = tadGor(b) && !S.durum.gizli.includes(b)); }
function taban(o) { return S.durum.yeni && YEN()?.yuzey?.[o.userData.anahtar] || null; }
function yeniHal() { const y = YEN(); return y ? { yeni: 1, kapi: JSON.parse(JSON.stringify(y.kapi || {})) } : {}; }

// ------------------------------------------------------------ esya
const KAPI = kapiKur({ S, B, sahne, maxA, malzeme, isikSec, TL });
const PRIZ = prizKur({ S, B, sahne, malzeme, yamaE, isikUygula: () => isikUygula() });   // priz ve anahtarlar: priz.js   // ic kapi modelleri: kapi.js
const DOS = dosemeKur({ S, maxA });
const esyaG = new THREE.Group(); sahne.add(esyaG); esyaG.addEventListener('childremoved', e => { e.child.userData.lamba?.dispose(); e.child.traverse(o => aynaM.get(o)?.rt.dispose()); }); const gl = new GLTFLoader(), mod = {};
const halka = new THREE.Box3Helper(new THREE.Box3(), 0xe3a45b); halka.visible = false; sahne.add(halka);
const YUMUSAK = ['Masa ve sehpa', 'Süs', 'Halı ve perde', 'Aydınlatma'], malBul = id => S.kat.malzeme.find(m => m.id === id);
// ---- kendi esyalari: tarayicinin kendi deposunda (IndexedDB) durur
const vt = () => new Promise((c, r) => { const q = indexedDB.open('ev3d-esya', 1); q.onupgradeneeded = () => q.result.createObjectStore('e', { keyPath: 'id' }); q.onsuccess = () => c(q.result); q.onerror = () => r(q.error); });
const vtIs = async (m, a, mod = 'readwrite') => { const d = await vt(); return new Promise((c, r) => { const t = d.transaction('e', mod), q = t.objectStore('e')[m](...(a === undefined ? [] : [a])); t.oncomplete = () => { c(q.result); d.close(); }; t.onabort = t.onerror = () => { r(t.error || q.error); d.close(); }; }); };   // yer yoksa istek 'oldu' der, islem sonunda geri alinir: islemin bitmesi beklenir
const KENDI = 'Kendi eşyan', kok = u => u.kalip || u.id, grp = u => u.kgrup || u.grup, aile = u => u.yerel?.aile || u.id, sablonBul = k => k?.startsWith('b:') ? { id: k, bic: k.slice(2), ...PARCA[k.slice(2)] } : k && S.kat.urun.find(q => q.id === k), sade = s => (s || '').toLocaleLowerCase('tr').replace(/[çğıöşüâî]/g, h => 'cgiosuai'['çğıöşüâî'.indexOf(h)]);
const kendiUrun = r => { const t = sablonBul(r.kalip), s = r.gor === 'sablon' && t, th = Object.entries(r.nere || {}).filter(([, k]) => k === 'tahmin' || k === 'foto').map(([e]) => EKAD[e].toLocaleLowerCase('tr'));
  return { ...(s ? t.bic ? { bic: t.bic, parca: t.parca, pm: r.pm, ters: r.ters } : { f: t.f, ao: t.ao, ham: t.ham, parca: t.parca, pm: r.pm, ters: r.ters, g: t.g && [t.g[0] * r.olcu[0] / t.olcu[0], t.g[1] * r.olcu[1] / t.olcu[1]] } : { ham: 1 }), golge: r.yuk || r.olcu[2] < .06 ? 0 : s && t.bic ? t.golge || 0 : s ? 0 : r.glb ? .3 : 1, id: r.id, ad: r.ad, grup: KENDI, kgrup: t?.grup, kalip: t?.id, tavan: t?.tavan, ustune: r.ustune, gomme: r.gomme, yerel: r, silik: r.silik, eskiS: r.eski, olcu: r.olcu, resim: r.resim || s && t.resim && D + t.resim, yuk: r.yuk || 0,
    not: [s ? t.bic === 'kutu' ? 'Düz bir kutu olarak duruyor.' : `Şekli${r.renkK === 'tahmin' || r.renksiz ? ' ve rengi' : ''} örnek.` : r.glb || r.link && (r.tur === 'hali' || r.tur === 'tablo') ? '' : 'Kutu olarak duruyor; sığıyor mu, nasıl durur diye bakmak için.', th.length ? `Tahmin olan ölçü: ${th.join(', ')}. Almadan önce ölç.` : s ? 'Ölçüsü ürünün ölçüsü.' : '', r.tur === 'firin' && !r.yuk ? 'Ankastre fırın dolabın içine girer, burada yerde duruyor.' : ''].filter(Boolean).join(' ') }; };
// duzeltilen esyanin eski olcusu de saklanir: geri al ve kayitli secenekler onu gosterir. Hicbir duzende kalmayanlar acilista silinir
async function kendiYukle() { S.vtHata = 0; try { const l = await vtIs('getAll', undefined, 'readonly'); let ad = ''; try { ad = (localStorage.getItem('ev3d') || '') + (localStorage.getItem('ev3d-secenek') || ''); } catch { ad = null; } for (const r of l) { if (ad !== null && (r.eski || r.silik) && !ad.includes(`"${r.id}"`)) { if (!r.eskiT) { r.eskiT = Date.now(); vtIs('put', r).catch(() => { }); } else if (Date.now() - r.eskiT > 6048e5) { vtIs('delete', r.id).catch(() => { }); continue; } } S.kat.urun.push(kendiUrun(r)); } } catch (e) { console.warn(e); S.vtHata = 1; } }   // bir hafta beklenir: acik baska bir sekme hala kullaniyor olabilir
const kendiListe = () => { const m = new Map(), var_ = new Set(esyaG.children.map(k => k.userData.id)); for (const u of S.kat.urun) if (u.yerel && !u.silik) { const a = aile(u), e = m.get(a), p = q => var_.has(q.id) * 2 + !q.eskiS; if (!e || p(u) >= p(e)) m.set(a, u); } return [...m.values()]; };
// magazadan ya da dosyadan gelen 3D model disaridan baska bir sey cekemesin
const glY = (() => { const m = new THREE.LoadingManager(); m.setURLModifier(u => /^(blob|data):/.test(u) ? u : 'data:,'); return new GLTFLoader(m); })(), glbAc = async b => { const s = (await glY.parseAsync(b.slice(0), '')).scene, l = []; s.traverse(o => (o.isLight || o.isCamera) && l.push(o)); l.forEach(o => o.removeFromParent()); return s; };   // modelin icindeki isik butun odayi aydinlatmasin
async function yerelModel(r) {
  if (r.glb) return glbAc(r.glb);
  const [w, d, h] = r.olcu, g = new THREE.Group();
  if (r.link && r.tur === 'hali') { const y = r.yuvarlak, k = new THREE.MeshPhysicalMaterial({ color: r.renk || '#d8d4cc', roughness: .95 }), a = new THREE.Mesh(y ? new THREE.CylinderGeometry(w / 2, w / 2, h, 72) : new THREE.BoxGeometry(w, h, d), k); g.add(a); if (r.foto) { const t = await TL.loadAsync(r.foto); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = maxA; const q = new THREE.Mesh(y ? new THREE.CircleGeometry(w / 2 * .995, 72) : new THREE.PlaneGeometry(w, d), new THREE.MeshPhysicalMaterial({ map: t, roughness: .95 })); q.rotation.x = -Math.PI / 2; q.position.y = h / 2 + .0008; g.add(q); } return g; }
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshPhysicalMaterial({ color: r.renk || '#d8d4cc', roughness: .55 })); g.add(m);
  if (r.foto) { const t = await TL.loadAsync(r.foto); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = maxA; const q = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshPhysicalMaterial({ map: t, roughness: .5 })); q.position.z = d / 2 + .0008; g.add(q); }
  return g;
}
const kilit = async f => { const ic = $('#panel .ic'); ic.inert = true; try { return await f(); } finally { setTimeout(() => ic.inert = false, 450); } };   // cift tik, ardindan acilan paneldeki dugmeye basmasin
const resimKucult = async (f, mx) => { const b = await createImageBitmap(f), k = Math.min(1, mx / Math.max(b.width, b.height)), c = document.createElement('canvas'); c.width = Math.round(b.width * k); c.height = Math.round(b.height * k); const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(b, 0, 0, c.width, c.height); b.close(); const o = document.createElement('canvas'); o.width = o.height = 1; const y = o.getContext('2d'); y.drawImage(c, c.width * .3, c.height * .3, c.width * .4, c.height * .4, 0, 0, 1, 1); const [r, g, a] = y.getImageData(0, 0, 1, 1).data; return { u: c.toDataURL('image/webp', .85), renk: `rgb(${r},${g},${a})` }; };
function kendiForm() {
  const g = (ad, o) => el('input', { type: 'number', min: 1, max: 600, inputMode: 'decimal', placeholder: ad, ...o }), ad = el('input', { type: 'text', placeholder: 'Adı, örnek: IKEA kitaplık' }), w = g('En'), d = g('Derinlik'), h = g('Yüks.', { ariaLabel: 'Yükseklik' }), yk = g('0', { min: 0 }), ft = el('input', { type: 'file', accept: 'image/*' }), md = el('input', { type: 'file', accept: '.glb' }), u = el('p', { className: 'uyari' });
  const sat = (t, ...c) => el('label', { className: 'form' }, el('span', { textContent: t }), ...c);
  panel('Kendi eşyanı ekle', [el('p', { textContent: 'Ürün sayfasındaki ölçüleri yaz. Fotoğraf eklersen ön yüzüne kaplanır.' }), sat('Adı', ad), sat('Ölçü (cm)', el('div', { className: 'uclu' }, w, d, h)), sat('Yerden yükseklik (cm), duvara asılıyorsa', yk), sat('Önden fotoğrafı (isteğe bağlı)', ft), sat('3D dosyası, .glb (varsa)', md), u,
    el('div', { className: 'sat' }, el('button', { textContent: 'Odaya koy', onclick: e => kilit(async () => {
      e.target.disabled = true; u.textContent = '';
      try {
        const r = { id: 'ben_' + Date.now(), ad: ad.value.trim() || 'Eşyam', yuk: (+yk.value || 0) / 100 }; let o = [w, d, h].map(i => +i.value / 100);
        if (md.files[0]) { r.glb = await md.files[0].arrayBuffer(); const b = new THREE.Box3().setFromObject(await glbAc(r.glb)).getSize(new V3()), v = [b.x, b.z, b.y]; const i = o.findIndex(q => q > 0), k = i < 0 ? 1 : o[i] / v[i]; o = o.map((q, j) => q > 0 ? q : v[j] * k); }
        if (o.some(q => !(q > 0) || q > 6)) { u.textContent = 'En, derinlik ve yüksekliği santim olarak yaz.'; e.target.disabled = false; return; }
        r.olcu = o; if (ft.files[0]) try { const f = await resimKucult(ft.files[0], 1200); r.foto = f.u; r.renk = f.renk; r.resim = (await resimKucult(ft.files[0], 300)).u; } catch { u.textContent = 'Bu fotoğraf açılamadı, başka bir fotoğraf seç.'; e.target.disabled = false; return; }
        let kal = 1; try { await vtIs('put', r); } catch { kal = 0; } const n = kendiUrun(r); if (!kal) n.not = 'Tarayıcı kaydedemedi, sayfayı kapatınca silinir.'; S.kat.urun.push(n); await ekle(n);
      } catch (x) { console.warn(x); u.textContent = md.files[0] ? 'Bu dosya açılamadı. 3D dosyası .glb olmalı.' : 'Eklenemedi, bir daha dene.'; e.target.disabled = false; }
    }) }))]);
}
// ---- linkten esya: sayfayi scripts/link.py okur, eksik kalani ture ve fotografa gore tahmin edilir
let turler = null, linkNo = 0; const EK = ['en', 'der', 'yuk'], EKAD = { en: 'En', der: 'Derinlik', yuk: 'Yükseklik' }, NERE = { sayfa: 'sayfada yazıyor', link: 'linkte yazıyor', foto: 'fotoğraftan', model: '3D modelden', tahmin: 'tahmin', sen: 'sen yazdın' }, AHSAP = /ceviz|meşe|kayın|ahşap|wenge|kahve/i, dugme = (t, on, f) => el('button', { type: 'button', className: on ? 'on' : '', textContent: t, onclick: f });
const turBul = id => turler.find(t => t.id === id) || turler.at(-1), yuv = v => v > 8 ? Math.round(v) : Math.round(v * 10) / 10, AYNALI = ['ayna', 'boyayna', 'aynadolap'], gercekUrl = u => /^https?:/.test(u || '') && !/yapistirilan/.test(u);
function tahminEt(t, o) { const k = o.en.k !== 'tahmin' ? o.en.v / t.olcu[0] : 1; if (t.esit && o.en.k !== 'tahmin' && o.der.k === 'tahmin') { o.der = { v: o.en.v, k: 'tahmin' }; o.yuk.k === 'tahmin' && (o.yuk = { v: yuv(t.olcu[2] * k ** .35), k: 'tahmin' }); return; } EK.forEach((e, i) => { if (o[e].k === 'tahmin') o[e] = { v: yuv(t.olcu[i] * (i ? k ** .35 : 1)), k: 'tahmin' }; }); }
function fotodanOlcu(t, o, f) { // tam onden fotograf: bilinmeyen kenar orandan cikar
  if (!(f?.on || (f?.yassi || f?.yuvarlak) && t.id === 'hali') || !t.flat && t.id !== 'hali') return; const b = t.id === 'hali' ? 'der' : 'yuk', B = o.en.k !== 'tahmin', C = o[b].k !== 'tahmin', T = t.olcu[0] / t.olcu[b === 'der' ? 1 : 2], q = b === 'der' && f.oran < 1 ? 1 / f.oran : f.oran; if (B && C || Math.abs(Math.log(q / T)) > 1.1) return;
  const A = o.en.v * o[b].v; if (B) o[b] = { v: yuv(o.en.v / q), k: 'foto' }; else if (C) o.en = { v: yuv(o[b].v * q), k: 'foto' }; else { o.en = { v: yuv(Math.sqrt(A * q)), k: 'foto' }; o[b] = { v: yuv(Math.sqrt(A / q)), k: 'foto' }; }
}
const linkKutu = (d = '') => { const i = el('input', { type: 'text', inputMode: 'url', placeholder: 'https://… ürün linki', value: d, ariaLabel: 'Ürün linki', autocomplete: 'off', spellcheck: false, onfocus: () => setTimeout(() => i.select()) }), git = () => i.value.trim() ? linkGetir(i.value.trim()) : i.focus(); i.dataset.k = 'link'; i.addEventListener('paste', e => { const t = e.clipboardData?.getData('text').trim() || ''; if (/^https?:\/\/\S+$/.test(t)) { e.preventDefault(); i.value = t; git(); } else setTimeout(git); }); return el('form', { className: 'link', onsubmit: e => { e.preventDefault(); git(); } }, i, el('button', { type: 'submit', textContent: 'Bul' })); };
addEventListener('paste', e => { const t = e.clipboardData?.getData('text').trim() || ''; if (document.body.dataset.hazir && !e.target.closest?.('input,textarea,select') && /^https?:\/\/\S+$/.test(t)) { e.preventDefault(); linkGetir(t); } });   // link her yerden yapistirilabilir
const fotoAl = async (u, sn = 20) => { for (let i = 0; ; i++) { const q = await fetch('api/al?u=' + encodeURIComponent(u), { signal: AbortSignal.timeout(sn * 1000) }); if (q.ok) return q.blob(); if (i || q.status !== 502) throw Error('foto'); await new Promise(c => setTimeout(c, 1200)); } };   // internet bir an kesilirse bir kez daha dener
// gercek 3D (Tripo, fal.ai): secili fotograf sunucuya gider (yayin/api/model3d.js, yerelde scripts/sunucu.py); anahtar sayfada yok
const GERCEK = ['glb', 'tripo']; let tripoSur = 0;
const tripoHazir = (r, q) => !!r.tripoVeri && (!q || (q.u ? r.tripoU === q.u : r.tripoQ === q));   // model bu fotograftan mi yapildi
async function tripoYap(r, q, v, yaz) {
  const t0 = Date.now(), sure = () => Math.round((Date.now() - t0) / 1000), oku = async x => { let j = {}; try { j = await x.json(); } catch { } if (!x.ok || j.hata) throw Error(j.hata || 'Olmadı, tekrar dene.'); return j; };
  const bm = q.f.bm, o = Math.min(1, 1536 / Math.max(bm.width, bm.height)), cv = Object.assign(document.createElement('canvas'), { width: Math.round(bm.width * o), height: Math.round(bm.height * o) }), cx = cv.getContext('2d'); cx.fillStyle = '#fff'; cx.fillRect(0, 0, cv.width, cv.height); cx.drawImage(bm, 0, 0, cv.width, cv.height); const resim = cv.toDataURL('image/jpeg', .9);   /* fotograf sayfadan gider: magazanin sunucusu fal'a kapali olabilir */ yaz('3D model üretiliyor… (ilk sırada bekliyor)'); let x;
  try { x = await fetch('api/model3d', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ resim }), signal: AbortSignal.timeout(30000) }); } catch { throw Error(WEB ? 'Olmadı, internetine bakıp tekrar dene.' : 'Gerçek 3D parçasına ulaşamadım. “Evi Gez” penceresini kapatıp yeniden aç.'); }
  const { id } = await oku(x); let glb = null, hata = 0;
  while (!glb) {
    if (sure() > 900) throw Error('Çok uzun sürdü, olmadı. Biraz sonra tekrar dene.'); await new Promise(c => setTimeout(c, 4000));
    let j; try { j = await oku(await fetch('api/model3d?id=' + encodeURIComponent(id), { signal: AbortSignal.timeout(30000) })); hata = 0; } catch (e) { if (++hata < 3 && !/hak|bakiye|anahtar|bulunamadı|yapılamadı|Olmadı/.test(e.message)) continue; throw e; }
    if (j.glb) glb = j.glb; else yaz(j.durum === 'sira' ? `3D model üretiliyor… (sırada${j.sira ? `, önünde ${j.sira} iş` : ''}, ${sure()} sn)` : `3D model üretiliyor… ${sure()} sn (genelde 2-7 dk sürer, sayfayı kapatma)`);
  }
  yaz('3D model hazır, indiriyorum…'); let b = null;
  try { const d = await fetch(glb, { mode: 'cors', credentials: 'omit', referrerPolicy: 'no-referrer', signal: AbortSignal.timeout(90000) }); if (d.ok) b = await d.arrayBuffer(); } catch { }   // dogrudan (internet surumunun 4,5 MB siniri yok)
  if (!b) try { b = await (await fotoAl(glb, 90)).arrayBuffer(); } catch { throw Error('Model yapıldı ama indiremedim. Tekrar dene.'); }
  const m = new THREE.Box3().setFromObject(await glbAc(b)).getSize(new V3()), M = [m.x, m.z, m.y]; if (M.filter(k => k > 1e-4).length < 3) throw Error('Olmadı, tekrar dene.');
  // olcu: model esit buyutulur ki bicimi bozulmasin. Olcek: senin yazdigin, yoksa sayfada yazan olculer (yatayda buyuk buyukle eslesir), yoksa turun yuksekligi
  const sen = EK.filter(e => v.olcu[e].k === 'sen'), bil = sen.length ? sen : EK.filter(e => ['sayfa', 'link'].includes(v.olcu[e].k)), yat = bil.filter(e => e !== 'yuk').sort((a, c) => v.olcu[c].v - v.olcu[a].v), myat = [M[0], M[1]].sort((a, c) => c - a);
  const oran = [...(bil.includes('yuk') ? [v.olcu.yuk.v / M[2]] : []), ...yat.map((e, i) => v.olcu[e].v / myat[i])], k = oran.length ? Math.exp(oran.reduce((a, c) => a + Math.log(c), 0) / oran.length) : v.olcu.yuk.v / M[2];
  EK.forEach((e, i) => { if (v.olcu[e].k !== 'sen') v.olcu[e] = { v: yuv(M[i] * k), k: 'model' }; });
  r.tripoVeri = b; r.tripoU = q.u || null; r.tripoQ = q; r.tripoM = M; console.info('tripo', sure() + ' sn', (b.byteLength / 1e6).toFixed(1) + ' MB');
}
// fotograflar birlikte iner, tek tek acilir (bellek); ek: her gelen icin
const fotolar = (l, ipucu, F, ek) => { let kuy = Promise.resolve(); return Promise.all(l.map((u, i) => fotoAl(u).then(b => kuy = kuy.then(async () => { try { const f = await incele(b, ipucu); if (Math.min(f.bm.width, f.bm.height) > 90) { F.push({ u, f, no: i }); ek?.(); } } catch { } })).catch(() => { }))); };
async function linkGetir(url, ek) {
  if (/^https?:\/\/([\w-]+\.)*(pinterest\.[a-z.]+|pin\.it|pinimg\.com)(\/|$)/i.test(url)) { sec(null); linkNo++; return panel('Pinterest', [el('p', { className: 'uyari', textContent: PIN }), el('h3', { textContent: 'Resimdeki ne?' }), el('div', { className: 'sat' }, el('button', { textContent: 'Zemin, fayans', onclick: () => dosP().foto(null) }), el('button', { textContent: 'Kapı', onclick: () => kapiP().onuneFoto() }), el('button', { textContent: 'Eşya', onclick: kendiForm }))]); }
  if (!ek && linkGetir.y === url && $('#panel .bekle')) return;   // cift tik sayfayi iki kez indirmesin
  linkGetir.y = url; const no = ++linkNo, P = 'Linkten ekle', yaz = t => panel(P, [linkKutu(url), el('p', { className: 'bekle', textContent: t })]), dur = () => no !== linkNo || $('#panel').hidden || $('#panel h2').textContent !== P; if (!ek) sec(null); yaz('Sayfaya bakıyorum…'); let r;
  try { turler ||= await (await fetch(D + 'turler.json')).json(); const q = await fetch('api/link', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ url, ...ek }), signal: AbortSignal.timeout(90000) }); if (!q.ok && !(q.headers.get('Content-Type') || '').includes('json')) throw 0; r = await q.json(); } catch { r = { hata: WEB ? 'Linki okuyamadım. İnternetine bakıp yeniden dene, olmazsa elle ekle.' : 'Linki okuyan parçaya ulaşamadım. “Evi Gez” penceresini kapatıp yeniden aç, sonra tekrar dene.' }; }
  if (dur()) return; if (!r.ok) return panel(P, [linkKutu(url), el('p', { className: 'uyari', textContent: r.hata || 'Bu linki okuyamadım.' }), el('div', { className: 'sat' }, dugme('Elle ekle', 0, kendiForm))]);
  const t = turBul(r.tur), v = { ad: r.turBelirsiz && r.ad === 'Diğer' ? '' : r.ad, tur: t.id, olcu: r.olcu, yerden: t.yerden || 0, ters: r.yon === 'sol', gor: null, i: 0 }, F = []; let acik = 0; r.resimler = r.resimler.slice(0, 7);
  if (r.resimler.length) { yaz('Buldum, fotoğraflarına bakıyorum…'); const hep = fotolar(r.resimler, r.renk?.c, F, () => { if (!acik || dur() || !$('#panel .dip')) return; if (F.length === 1 && !v.el) secimYap(r, F, v); formTaze(); }); await Promise.race([hep, new Promise(c => setTimeout(c, 4000))]); F.sort((a, b) => a.no - b.no); }
  if (r.glb) try { if (dur()) return; yaz('Mağazanın 3D modelini indiriyorum…'); r.glbVeri = await (await fotoAl(r.glb, 45)).arrayBuffer(); const b = new THREE.Box3().setFromObject(await glbAc(r.glbVeri)).getSize(new V3()), m = [b.x, b.z, b.y]; if (m.some(q => q > 7) || m.filter(q => q > .005).length < 2) r.glbVeri = null; else EK.forEach((e, i) => { if (v.olcu[e].k === 'tahmin' && m[i] > .005) v.olcu[e] = { v: yuv(m[i] * 100), k: 'model' }; }); } catch { r.glbVeri = null; }
  if (dur()) return; secimYap(r, F, v); acik = 1; linkForm(r, F, v);
}
function yuvarlakMi(r, F, v) { // yuvarlak hali, ayna: bir kenar biliniyorsa digeri de o
  const h = v.tur === 'hali', a = v.tur === 'ayna', o = v.olcu, b = h ? 'der' : 'yuk', bil = k => o[k].k !== 'tahmin'; if (!h && !a || !(r.yuvarlak || /yuvarlak|round|daire/i.test(v.ad) || F.some(q => q.f.yuvarlak || a && q.f.sekil === 'yuvarlak'))) return false; if (bil('en') && bil(b)) return Math.abs(o.en.v - o[b].v) <= 6;
  if (bil('en')) o[b] = { v: o.en.v, k: 'foto' }; else if (bil(b)) o.en = { v: o[b].v, k: 'foto' }; else { const m = yuv(Math.sqrt(o.en.v * o[b].v)); o.en = { v: m, k: 'tahmin' }; o[b] = { v: m, k: 'tahmin' }; } return true;
}
function secimYap(r, F, v) { // en uygun fotograf ve gorunum
  const t = turBul(v.tur), h = t.id === 'hali', o = v.olcu, b = h ? 'der' : 'yuk'; v.yuvarlak = yuvarlakMi(r, F, v); v.sekil = sekilBul(v, t, F); const bil = o.en.k !== 'tahmin' && o[b].k !== 'tahmin', is = Math.log(o.en.v / o[b].v), A = F.map((q, i) => [i, Math.min(Math.abs(Math.log(q.f.oran) - is), h ? Math.abs(Math.log(q.f.oran) + is) : 9), q.f]).filter(([, d, f]) => !f.cizgi && (f.on || h && (f.yassi || f.yuvarlak) || !h && bil && !f.duz && d < .05 && Math.abs(is) > .15) && (!bil || d < .14)); if (bil) A.sort((x, y) => x[1] - y[1]);
  const on = (t.flat || h) && !AYNALI.includes(t.id) && A[0], tb = t.id === 'tablo' && F.length, iyi = [q => q.f.duz && !q.f.cizgi, q => !q.f.cizgi].map(f => F.findIndex(f)).find(i => i >= 0) ?? 0; v.i = on ? on[0] : iyi; if (on) fotodanOlcu(t, o, F[v.i].f); if (tb && !/geni|width|yuks|height|\ben\b|\bboy\b/.test(sade(`${o.en.p} ${o.yuk.p}`))) { const q = Math.log(F[v.i].f.oran), z = Math.log(o.en.v / o.yuk.v); if (q * z < 0 && Math.abs(z) > .1 && Math.abs(q + z) < .12) [o.en, o.yuk] = [o.yuk, o.en]; }   /* '100x75' yaziyor ama resim dik */ if (!v.yuvarlak) tahminEt(t, o); else if (o.yuk.k === 'tahmin' && h || o.der.k === 'tahmin' && !h) { const e = h ? 'yuk' : 'der'; o[e] = { v: t.olcu[h ? 2 : 1], k: 'tahmin' }; }
  renkSec(r, F, v, on); v.gor = r.glbVeri ? 'glb' : on || tb ? 'foto' : t.kalip !== 'kutu' ? 'sablon' : 'foto';
}
// fotograftaki renk sayfada yazan rengi inceltir; baska bir renge kaciyorsa (isik, zemin) sayfadaki kalir
const renkUyar = (a, b) => { const p = hexLab(a), q = hexLab(b), C = v => Math.hypot(v[1], v[2]), A = v => Math.atan2(v[2], v[1]), g = Math.abs(Math.atan2(Math.sin(A(p) - A(q)), Math.cos(A(p) - A(q)))) * 57.3; return Math.abs(p[0] - q[0]) < 32 && (C(p) < 6 ? C(q) < 8 : g < 18 && C(q) > C(p) * .5); };
function renkSec(r, F, v, on) { const f = F[v.i]?.f, c = r.renk?.c, foto = f?.renk && f.renk !== c && (!c || renkUyar(c, f.renk)) ? f.renk : null; v.renk = foto || c || on && f.orta || null; v.renkK = foto || !c && v.renk ? 'foto' : c ? r.kaynak === 'link' ? 'link' : 'sayfa' : 'tahmin'; }
const YAPIS = matchMedia('(pointer: coarse)').matches ? 'yazıya basılı tut, Tümünü seç, Kopyala de; sonra buraya basılı tutup Yapıştır de.' : ['A ile hepsini seç, ', 'C ile kopyala, buraya tıklayıp ', 'V yap.'].map(k => (/Mac/.test(navigator.platform) ? '⌘' : 'Ctrl+') + k).join('');
const yapistirKutu = r => el('div', { className: 'yap' }, el('p', { textContent: 'Tam ölçü için: ürün sayfasını aç, ' + YAPIS }), el('textarea', { rows: 2, placeholder: 'Sayfayı buraya yapıştır', ariaLabel: 'Kopyalanan sayfa', onpaste: e => { e.preventDefault(); const c = e.clipboardData, metin = c.getData('text/plain'), html = c.getData('text/html'); if ((metin + html).trim().length > 20) linkGetir(r.url, { metin: metin.slice(0, 4e5), html: html.slice(0, 12e6) }); } }));
const OKUTMUYOR = [, 'sayfasını programlara okutmuyor.', 'sayfası şu an açılmadı.', 'şu an çok yoğun, biraz sonra yeniden dene.', 'bu ürünü sayfasından kaldırmış.'];
// gec gelen fotograf formu tazeler; ama biri yazarken, listeden secerken ya da kaydederken bekler
let basili = 0; $('#panel').addEventListener('pointerdown', () => basili = 1, true); for (const t of ['pointerup', 'pointercancel']) addEventListener(t, () => setTimeout(() => basili = 0, 80), true);
function formTaze() { clearTimeout(formTaze.t); const ic = $('#panel .ic'), a = document.activeElement; if (!$('#panel .dip')) return; if (basili || tripoSur || ic.inert || ic.contains(a) && a.matches('input:not([type=file]),select,textarea')) formTaze.t = setTimeout(formTaze, 350); else linkForm.yen(); }
// bu esya bu odaya sigar mi: tavan, odanin eni boyu, duvara dayanan esyada en uzun bos duvar
function sigarMi(oda, t, [w, d, h], z0) {
  const O = S.ev.odalar[oda], H = O?.h || 2.6, c = v => Math.round(v * 100); if (!O || t.id === 'hali') return ''; if (h > H + .005 && !/^perde/.test(t.kalip)) return `Burada tavan ${c(H)} cm, bu eşya ${c(h)} cm: sığmaz.`; if (/^perde/.test(t.kalip)) return '';
  const X = O.p.map(q => q[0]), Y = O.p.map(q => q[1]), a = Math.max(...X) - Math.min(...X), b = Math.max(...Y) - Math.min(...Y); if (Math.max(w, d) > Math.max(a, b) || Math.min(w, d) > Math.min(a, b)) return `${O.ad} ${c(a)} × ${c(b)} cm: bu eşya buraya sığmaz.`;
  const u = t.flat || t.yerden > 60 ? uzunDuvar(oda, z0, h) : 9; return w > u + .02 ? `Burada en uzun boş duvar ${c(u)} cm, bu eşya ${c(w)} cm: duvara sığmaz.` : '';
}
function linkForm(r, F, v, eski) {
  linkForm.yen = () => { const ic = $('#panel .ic'), y = ic.scrollTop, a = document.activeElement, ad = q => q.dataset.k || q.ariaLabel || q.textContent, k = ic.contains(a) && ad(a), sl = a?.type === 'text' && [a.selectionStart, a.selectionEnd]; linkForm(r, F, v, eski); ic.scrollTop = y; const n = k && [...ic.querySelectorAll(a.tagName)].find(q => ad(q) === k); if (n) { n.focus({ preventScroll: true }); if (sl) n.setSelectionRange(...sl); } };   // yeniden cizince yazilan yer kaybolmasin
  const yen = linkForm.yen, t = turBul(v.tur), key = (k, e) => (e.dataset.k = k, e), sat = (a, ...c) => el('label', { className: 'form' }, el('span', { textContent: a }), ...c), u = el('p', { className: 'uyari' }), tv = el('p', { className: 'uyari' }), tn = el('p', { className: 'tahminler' }), q = F[v.i], oda = eski ? r.kop?.userData.oda : ustten ? 'salon' : odaBul(kam.position.x, -kam.position.z), sor = r.turBelirsiz && !v.turSec, sart = sor && !v.ad && r.ad === 'Diğer', kut = {};
  const sig = () => { tv.textContent = EK.every(e => v.olcu[e].v > 0) ? sigarMi(oda, t, EK.map(e => v.olcu[e].v / 100), (v.yerden || 0) / 100) : ''; const l = EK.filter(e => ['tahmin', 'foto'].includes(v.olcu[e].k)).map(e => EKAD[e].toLocaleLowerCase('tr')); tn.textContent = l.length ? `Tahmin: ${l.join(', ')}` : ''; }; sig();
  const olcu = el('div', { className: 'uclu' }, ...EK.map(e => { const k = el('small', { className: v.olcu[e].k, textContent: NERE[v.olcu[e].k] }); return el('label', { className: 'form' }, el('span', { textContent: EKAD[e] }), kut[e] = key(e, el('input', { type: 'number', min: .3, max: 600, step: 'any', inputMode: 'decimal', value: v.olcu[e].v || '', oninput: x => { v.el = 1; v.olcu[e] = { v: +x.target.value, k: 'sen' }; k.className = 'sen'; k.textContent = NERE.sen; x.target.classList.remove('hata'); u.textContent = ''; if (v.gor === 'tripo' && r.tripoM && +x.target.value > 0) { const c = +x.target.value / r.tripoM[EK.indexOf(e)]; for (const [j, f] of EK.entries()) if (f !== e && v.olcu[f].k === 'model') { v.olcu[f] = { v: yuv(r.tripoM[j] * c), k: 'model' }; kut[f].value = v.olcu[f].v; } } sig(); } })), k); }));
  const gor = [r.glbVeri && ['glb', 'Mağazanın 3D modeli'], t.kalip !== 'kutu' && ['sablon', t.id === 'kutu' ? 'Düz kutu' : 'Benzer model'], (q || t.id !== 'kutu' && t.id !== 'hali') && ['foto', t.id === 'hali' ? 'Fotoğraftaki desen' : t.id === 'tablo' && q ? 'Fotoğraftaki resim' : q ? 'Fotoğraflı kutu' : 'Kutu'], (q || r.tripoVeri) && !['hali', 'tablo'].includes(t.id) && ['tripo', 'Gerçek 3D (Tripo)']].filter(Boolean); if (!gor.some(g => g[0] === v.gor)) v.gor = gor[0][0]; const renksiz = t.renksiz && v.gor === 'sablon', rk = el('small', { textContent: NERE[v.renkK] || '', className: v.renkK || '' });
  const turSec = id => { v.tur = id; v.el = 1; v.turSec = 1; const n = turBul(id); v.yerden = n.yerden || 0; v.gor = r.glbVeri ? 'glb' : n.id === 'tablo' && F.length ? 'foto' : n.kalip !== 'kutu' ? 'sablon' : 'foto'; EK.forEach(k => { if (v.olcu[k].k === 'foto') v.olcu[k].k = 'tahmin'; }); v.yuvarlak = yuvarlakMi(r, F, v); v.sekil = sekilBul(v, n, F); if (!v.yuvarlak) tahminEt(n, v.olcu); yen(); };
  const ekF = el('input', { type: 'file', accept: 'image/*', ariaLabel: 'Fotoğraf seç', onchange: async e => { try { F.push({ f: await incele(e.target.files[0], r.renk?.c) }); v.i = F.length - 1; v.el = 1; renkSec(r, F, v); } catch { u.textContent = 'Bu fotoğraf açılamadı.'; return; } yen(); } });
  const adS = sat('Adı', key('ad', el('input', { type: 'text', value: v.ad, maxLength: 110, placeholder: 'Örnek: gri köşe koltuk', oninput: e => { v.ad = e.target.value; v.el = 1; }, onchange: () => { if (sor) { const n = turAd(v.ad); if (n && n !== v.tur) turSec(n); } } }))), turS = sat('Türü', key('tur', el('select', { onchange: e => e.target.value && turSec(e.target.value) }, ...(sart ? [el('option', { value: '', textContent: 'Seç…', selected: true })] : []), ...turler.map(x => el('option', { value: x.id, textContent: x.ad, selected: !sart && x.id === v.tur })))));
  const sekiller = SEKILLI.includes(t.id) ? ['kose', 'yuvarlak', 'oval', 'kemer'] : t.id === 'hali' ? ['kose', 'yuvarlak'] : [], sk = t.id === 'hali' ? v.yuvarlak ? 'yuvarlak' : 'kose' : v.sekil || 'kose', sekilSec = a => { v.sekil = a; v.el = 1; v.yuvarlak = a === 'yuvarlak'; if (v.yuvarlak) { const b = t.id === 'hali' ? 'der' : 'yuk', e = v.olcu.en.k === 'tahmin' && v.olcu[b].k !== 'tahmin' ? 'en' : b; v.olcu[e] = { v: v.olcu[e === b ? 'en' : b].v, k: v.olcu[e].k === 'sen' ? 'sen' : 'tahmin' }; } yen(); };
  panel(eski ? 'Eşyayı düzelt' : 'Linkten ekle', [!eski && linkKutu(gercekUrl(r.url) ? r.url : ''), r.okutmuyor && el('p', { className: 'uyari', textContent: `${r.magaza} ${OKUTMUYOR[r.okutmuyor] || OKUTMUYOR[1]} ${sart ? 'Linkte ürünün adı da yazmıyor.' : 'Adını linkten aldım, gerisini tahmin ettim.'}` }), sart && el('p', { textContent: 'Ne olduğunu yaz ya da seç, ölçüsünü ve modelini ona göre doldurayım.' }), sart && adS, sart && turS, r.okutmuyor && yapistirKutu(r), !eski && q && /\bkapi(si|lar|lari)?\b/.test(sade(v.ad)) && el('div', { className: 'sat', style: 'margin:0 0 12px' }, el('button', { type: 'button', className: 'ana', textContent: 'Bu bir kapı: evdeki kapıya tak', onclick: async e => { e.target.disabled = true; try { const b = await fotoAl(q.u), id = kapiP().enYakin; kapiP().onuneFoto(); kapiP().foto(id(), b); } catch { e.target.disabled = false; } } })),
    q && el('div', { className: 'buyuk', style: `background-image:url(${q.k ||= kirp(q.f, 480, { tam: 1 })})` }), F.length > 1 && el('div', { className: 'serit' }, ...F.map((w, i) => el('button', { type: 'button', className: i === v.i ? 'on' : '', ariaLabel: `${i + 1}. fotoğraf`, style: `background-image:url(${w.s ||= kirp(w.f, 120, { tam: 1 })})`, onclick: () => { v.i = i; v.el = 1; renkSec(r, F, v); yen(); } }))),
    !sart && adS, !sart && turS, sor && !sart && el('p', { textContent: 'Türünden emin olamadım. Doğrusunu seçersen ölçüsünü ve modelini ona göre doldururum.' }),
    el('h3', { textContent: 'Ölçüsü (cm)' }), olcu, tv, tn.textContent && el('p', { textContent: 'Turuncu yazanlar sayfada yoktu, ben doldurdum. Almadan önce gerçeğine bak.' }),
    el('h3', { textContent: 'Görünümü' }), el('div', { className: 'sekme' }, ...gor.map(([g, a]) => dugme(a, g === v.gor, () => { v.gor = g; v.el = 1; yen(); }))), t.id === 'kose' && v.gor === 'sablon' && el('div', { className: 'sekme' }, dugme('Köşesi sağda', !v.ters, () => { v.ters = false; yen(); }), dugme('Köşesi solda', v.ters, () => { v.ters = true; yen(); })), v.gor === 'tripo' && el('p', { className: 'not', textContent: tripoHazir(r, q) ? 'Bu fotoğrafın 3D modeli hazır.' : 'Seçili fotoğraftan gerçek 3D model yapılır: yaklaşık 0,30 $, 2-7 dk sürer. Ürünün tek başına göründüğü fotoğrafı seç.' }), sekiller.length > 0 && !GERCEK.includes(v.gor) && el('div', { className: 'sekme' }, ...sekiller.map(a => dugme({ kose: 'Köşeli', yuvarlak: 'Yuvarlak', oval: 'Oval', kemer: 'Kemerli' }[a], a === sk, () => sekilSec(a)))),
    renksiz ? el('p', { textContent: 'Bu modelin rengi örnek; üründeki farklı olabilir.' }) : !GERCEK.includes(v.gor) && el('div', { className: 'sat renk' }, el('label', {}, el('span', { textContent: 'Rengi ' }, rk), key('renk', el('input', { type: 'color', value: v.renk || '#d8d4cc', oninput: e => { v.renk = e.target.value; v.renkK = 'sen'; v.el = 1; rk.textContent = NERE.sen; rk.className = 'sen'; } })))), sat(q ? 'Başka fotoğraf (istersen)' : 'Fotoğrafı (istersen)', ekF),
    el('div', { className: 'sat dip' }, u, tn, el('button', { type: 'button', className: 'ana', textContent: eski ? 'Kaydet' : 'Odaya koy', onclick: async e => {
      if (sart) { u.textContent = 'Önce ne olduğunu seç.'; turS.querySelector('select').focus(); return; } const kt = EK.filter(k => !(v.olcu[k].v > 0) || v.olcu[k].v > 600); for (const k of EK) kut[k].classList.toggle('hata', kt.includes(k)); if (kt.length) { u.textContent = `${kt.map(k => EKAD[k]).join(', ')}: santim olarak yaz, en fazla 600.`; kut[kt[0]].scrollIntoView({ block: 'center' }); kut[kt[0]].focus({ preventScroll: true }); return; }
      e.target.disabled = true; u.textContent = ''; if (v.gor === 'tripo' && !tripoHazir(r, q)) { tripoSur = 1; try { await tripoYap(r, q, v, m => u.textContent = m); } catch (x) { u.textContent = x.message || 'Olmadı, tekrar dene.'; e.target.disabled = false; return; } finally { tripoSur = 0; } if (!e.target.isConnected) return; u.textContent = ''; } kilit(async () => { try { await linkKaydet(r, F, v, eski); } catch (x) { console.warn(x); u.textContent = 'Eklenemedi, bir daha dene.'; e.target.disabled = false; } }); } })),
    (r.fiyat || gercekUrl(r.url)) && el('p', { className: 'alt' }, r.fiyat ? r.fiyat + ' · ' : '', gercekUrl(r.url) ? el('a', { href: r.url, target: '_blank', rel: 'noopener noreferrer', textContent: 'Ürün sayfası' }) : '')]);
}
const turAd = a => { const s = ` ${sade(a).replace(/[^a-z0-9]+/g, ' ')} `; let e = null; for (const t of turler) for (const k of t.ara) { const i = k.length > 2 ? s.indexOf(' ' + k) : -1; if (i >= 0 && (!e || k.length > e[1])) e = [t.id, k.length]; } return e?.[0]; };   // elle yazilan addan tur
// urunun rengi benzer modelde hangi parcaya gider; yazmayanlarda: ayak disindaki butun parcalar. acikta: yalniz acik renkse (lamba sapkasi)
const RENKLI = { davlumbaz: ['celik'], havlupan: ['ayak'], sarkit: ['ayak'], lambader: ['ayak'], buz70: ['celik'], buz90: ['celik'], buz60: ['plastik'], camasir: ['plastik'], kuvet170: [], klozet: [] }, METAL = /inox|çelik|krom|altın|pirinç|bakır|bronz|gümüş|silver|gold|brass|chrome/i;
const maOrt = {}; async function pmBul(kal, r, v, t) { // benzer modelin parcalarina urunun rengi
  const u = sablonBul(kal), o = {}, c = v.renk; if (!u || !c || t.renksiz) return o; const L = hexLab(c), ad = `${v.ad} ${r.renk?.ad || ''}`, metal = METAL.test(ad), ahsap = AHSAP.test(ad) || !r.renk && v.renkK !== 'sen' && (t.flat || /masa|sehpa/.test(t.id)) && L[1] > 1 && L[2] > 11 && L[0] > 18 && L[0] < 82, D_ = 'Üründeki renk', id = 'renk' + c, boyali = { id, ad: D_, c, r: .35 };
  const ton = async m => ({ ...m, id, ad: D_, c: carpan(c, maOrt[m.d] ||= await ortRenk(yol(m.d))) }), kumas = await ton(malBul({ kadife: 'k1f5b4bvel', deri: 'kdccfbalea', bukle: 'kebe4d6cur', fitilli: 'kddd2bfrib' }[r.doku] || 'ke6e0d4rou')); let agac = null;
  if (ahsap) { let e = 1e9; for (const m of ['m18', 'm19', 'm26'].map(malBul)) { const f = fark(hexLab(hex(...(maOrt[m.d] ||= await ortRenk(yol(m.d))))), L); if (f < e) { e = f; agac = f < 9 ? m : await ton(m); } } }
  const asil = u.urun || RENKLI[kal] || Object.keys(u.parca || {}).filter(n => n !== 'ayak' && !(n === 'ahsap' && kal === 'berjer') && !(n === 'kumas2' && !/koltuk|kose/.test(kal))), l = ahsap && u.ahsapsa || [...asil, ...(L[0] > 62 ? u.acikta || (kal === 'lambader' ? ['kumas2'] : []) : [])];
  if (/^perde/.test(kal) && /\btul/.test(sade(v.ad))) o.tul = { id, ad: D_, c, r: 1, tul: 1 };
  for (const n of l) { const s = u.parca?.[n]?.sinif; if (n === 'seramik') { if (r.renk || v.renkK === 'sen') o[n] = { ...boyali, r: .08, cc: 1 }; } else if (s === 'kumas') o[n] = ahsap && u.ahsapsa ? agac : kumas; else if (s === 'hali') o[n] = await ton(malBul('he8e0d2')); else if (s === 'ayak' || n === 'celik') o[n] = ahsap && s ? agac : { ...boyali, r: metal ? .3 : .4, m: metal || n === 'celik' && /gri/i.test(ad) ? .9 : .1 }; else o[n] = agac || boyali; }
  return o;
}
const SEKILLI = ['ayna', 'boyayna'], sekilBul = (v, t, F = []) => { const s = sade(v.ad), f = SEKILLI.includes(t.id) && F.find(q => q.f.sekil && q.f.sekil !== 'kose')?.f.sekil; return v.yuvarlak || /yuvarlak|round|daire/.test(s) ? 'yuvarlak' : f ? f : /\boval/.test(s) ? 'oval' : /kemer|arch/.test(s) ? 'kemer' : /dikdortgen|\bkare\b|rectang|square/.test(s) ? 'kose' : ''; };
async function linkKaydet(r, F, v, eski) {
  const kn = kurNo;
  const t = turBul(v.tur), q = F[v.i], h = t.id === 'hali', o = EK.map(e => v.olcu[e].v / 100), yv = h && v.yuvarlak && Math.abs(o[0] - o[1]) < .065, rec = { id: 'ben_' + Date.now(), link: 1, ad: v.ad.trim() || t.ad, tur: t.id, kalip: yv && v.gor === 'sablon' ? 'b:hali' : t.kalip, gor: v.gor, olcu: o, yuk: v.yerden / 100, renk: v.renk || '#d8d4cc', renkK: v.renk ? v.renkK : 'tahmin', renksiz: t.renksiz, ters: v.ters, sekil: SEKILLI.includes(t.id) ? v.sekil : sekilBul(v, t), yuvarlak: yv, fotoU: q?.u, ustune: t.ustune, gomme: t.gomme, url: r.url, magaza: r.magaza, fiyat: r.fiyat, doku: r.doku, renkAd: r.renk, resimler: r.resimler, nere: Object.fromEntries(EK.map(e => [e, v.olcu[e].k])) };
  if (q) { rec.resim = kirp(q.f, 300, { tam: 1 }); rec.tam = kirp(q.f, 1200, { tam: 1 }); if (v.gor === 'foto') rec.foto = kirp(q.f, 1400, { zemin: q.f.yuvarlak ? '' : rec.renk, don: h && !q.f.yuvarlak && Math.sign(Math.log(q.f.oran)) !== Math.sign(Math.log(o[0] / o[1]) || 1) && Math.abs(Math.log(q.f.oran)) > .05 }); }
  if (rec.gomme) rec.yuk = Math.max(0, rec.yuk - o[2] + .008); if (v.gor === 'glb') rec.glb = r.glbVeri; if (r.glbVeri) rec.glbVeri = r.glbVeri; if (r.tripoVeri) { rec.tripoVeri = r.tripoVeri; rec.tripoU = r.tripoU; rec.tripoM = r.tripoM; } if (v.gor === 'tripo') rec.glb = r.tripoVeri; rec.pm = v.gor === 'sablon' ? await pmBul(rec.kalip, r, v, t) : undefined; if (eski) rec.aile = eski.aile || eski.id;
  if (!eski && gercekUrl(r.url)) { const ay = ['ad', 'tur', 'gor', 'renk', 'sekil', 'ters', 'fotoU'], e = S.kat.urun.find(u => u.yerel?.link && !u.silik && !u.eskiS && u.yerel.url === r.url && ay.every(k => (u.yerel[k] ?? '') === (rec[k] ?? '')) && o.every((x, i) => Math.abs(x - u.yerel.olcu[i]) < .001)); if (e) { await ekle(e); return; } }   // ayni urun ikinci kez: listede tek kart
  let kal = 1; try { await vtIs('put', rec); } catch (e) { console.warn(e); kal = 0; } const n = kendiUrun(rec); if (!kal) n.not = 'Tarayıcıda yer kalmadı, bunu kaydedemedim: sayfayı kapatınca silinir. ' + n.not;
  if (!eski) { S.kat.urun.push(n); await ekle(n); return; }
  // duzeltme: yeni kayit acilir, odadaki kopyalar yenisiyle degisir; eskisi geri al ve secenekler icin gizli kalir
  if (kn !== kurNo) { vtIs('delete', n.id).catch(() => { }); return; } gecmisEkle(); S.kat.urun.push(n); const e = S.kat.urun.find(x => x.id === eski.id); if (e && kal) { e.eskiS = eski.eski = 1; eski.eskiT = Date.now(); vtIs('put', eski).catch(() => { }); }
  const deg = (eski.tur || 'kutu') !== rec.tur || !!eski.yuk !== !!rec.yuk, rkD = deg || eski.renk !== rec.renk, boy = o.some((x, i) => Math.abs(x - eski.olcu[i]) > .002); let son = null, sonuc = null;
  for (const k of esyaG.children.filter(k => k.userData.id === eski.id)) {
    const s = kopyaDurum(k), a = k.rotation.y, bz = k.userData.b.z, sx = -Math.sin(a), sy = Math.cos(a); let x = k.position.x, y = -k.position.z; s.pm = rkD ? {} : Object.fromEntries(Object.entries(s.pm).filter(([p]) => n.parca?.[p])); if (rkD) delete s.rk; if (deg) delete s.z; else if (kok(n).startsWith('perde')) s.z = Math.max(0, (k.userData.zs || 0) + eski.olcu[2] - o[2]);   /* perde yukaridan asili kalir */
    if (!deg && odaBul(x + sx * (bz / 2 + .12), y + sy * (bz / 2 + .12)) !== k.userData.oda) { x += sx * (bz - o[1]) / 2; y += sy * (bz - o[1]) / 2; }   // sirti duvardaysa duvarda kalsin
    if (!odaBul(x, y)) { x = k.position.x; y = -k.position.z; }
    if (deg && n.yuk && !n.ustune) [x, y] = duvarYeri(n, x, y, k) || [x, y]; const us = ustler(k); esyaG.remove(k); const yk = await esyaKoy(n.id, x, y, a, s, true); if (kn !== kurNo) return; if (yk && (boy || deg)) { const e0 = yk.userData.el; if (!deg) yk.userData.el = 1; koy(yk, x, y); yk.userData.el = e0; } if (yk) ustKoy(us, yk); if (yk) { son = yk; if (k === r.kop) sonuc = yk; }
  }
  kaydet(); (sonuc ||= son) ? (sec(sonuc), goster(sonuc)) : $('#esya').click();
}
async function esyaDuzelt(k) {
  const r = k.userData.u.yerel, foto = r.tam || r.foto, F = []; turler ||= await (await fetch(D + 'turler.json')).json(); if (foto) try { F.push({ f: await incele(await (await fetch(foto)).blob(), r.renkAd?.c) }); } catch { }
  const R_ = { url: r.url || '', magaza: r.magaza, fiyat: r.fiyat, doku: r.doku, renk: r.renkAd, resimler: r.resimler, glbVeri: r.glbVeri || (r.gor !== 'tripo' ? r.glb : undefined), tripoVeri: r.tripoVeri, tripoU: r.tripoU, tripoM: r.tripoM, tripoQ: r.tripoVeri && r.tripoU === (r.fotoU || null) ? F[0] : undefined, kop: k, yuvarlak: r.yuvarlak }, v = { ad: r.ad, tur: r.tur || 'kutu', olcu: Object.fromEntries(EK.map((e, i) => [e, { v: Math.round(r.olcu[i] * 1000) / 10, k: r.nere?.[e] || 'sen' }])), yerden: r.gomme ? (turBul(r.tur).yerden || 0) : (r.yuk || 0) * 100, renk: /^#/.test(r.renk || '') && r.renkK !== 'tahmin' ? r.renk : F[0]?.f.renk || null, renkK: r.renkK || 'foto', ters: !!r.ters, yuvarlak: r.yuvarlak || r.sekil === 'yuvarlak', sekil: r.sekil, gor: r.gor || (r.glb ? 'glb' : 'foto'), i: 0, el: 1 }; if (S.secili !== k) return;
  F[0] && (F[0].u = r.fotoU); linkForm(R_, F, v, r); const kl = (r.resimler || []).filter(u => u !== r.fotoU); if (kl.length > (r.fotoU ? 0 : 1)) fotolar(kl, r.renkAd?.c, F, () => { if ($('#panel h2').textContent === 'Eşyayı düzelt' && S.secili === k) formTaze(); });
}
async function kendiSil(u) { gecmisEkle(); const l = S.kat.urun.filter(q => q.yerel && aile(q) === aile(u)); for (const k of [...esyaG.children]) if (l.some(q => q.id === k.userData.id)) { const us = ustler(k); esyaG.remove(k); ustKoy(us); } for (const q of l) { q.silik = q.yerel.silik = 1; q.yerel.eskiT = Date.now(); vtIs('put', q.yerel).catch(() => { }); } kaydet(); kapat(); $('#esya').click(); }   // kayit gizlenir; geri alinmaz ve secenekte de yoksa acilista silinir
async function modelAl(u) {
  if (u.bic) return kalipKur(u.bic, u.olcu, { sekil: u.yerel.sekil, duz: sade(u.ad) }); if (u.yerel && !u.f) return yerelModel(u.yerel);
  const g = (await gl.loadAsync(D + u.f)).scene; if (!u.ham) g.traverse(o => { if (o.isMesh) for (const k of ['uv', 'uv1']) { const a = o.geometry.attributes[k]; if (a && !a.ters) { for (let i = 0; i < a.count; i++) a.setY(i, 1 - a.getY(i)); a.ters = 1; } } });
  if (u.yerel && /^perde/.test(kok(u))) { const a = sade(u.ad), at = /\btul/.test(a) && !/fon|kalin|stor/.test(a) ? 'perde' : /\bfon\b/.test(a) && !/tul/.test(a) ? 'tul' : '', l = []; if (at) g.traverse(o => o.isMesh && o.material.name === at && l.push(o)); l.forEach(o => o.removeFromParent()); }
  if (u.ao) { u._ao = await TL.loadAsync(D + `urun/${kok(u)}_ao.webp`); u._ao.channel = 1; } if (u.g) u._g = await TL.loadAsync(D + `urun/${kok(u)}_g.webp`); return g;
}
const dokuBekle = async (k, n = 80) => { const l = []; k.traverse(o => { const m = o.material; if (m) for (const a of ['map', 'normalMap', 'roughnessMap', 'aoMap']) if (m[a]) l.push(m[a]); }); for (let i = 0; i < n && l.some(t => !t.image || t.image.complete === false || !t.image.width); i++) await new Promise(r => setTimeout(r, 50)); };
function esyaMal(k, o) { // parcanin malzemesi: kullanicinin sectigi > varsayilan > sabit
  const u = k.userData.u, n = o.userData.par; if (u.ham) return; if (n === 'ayna') return aynaYap(o); const t = k.userData.pm[n] || u.pm?.[n] || (u.parca?.[n] && malBul(u.parca[n].mal)) || S.kat.sabit[n] || { c: '#cccccc', r: .5 }, e = o.material; o.material = malzeme(n, t, true); o.material.name = n;
  if (u._ao && !o.material.transparent) o.material.aoMap = u._ao; if (e?.envMap) { o.material.envMap = e.envMap; } if (o.material.userData.isima) o.material.emissiveIntensity = S.isik === 'gece' ? 5 : .4; if (u.tavan) o.material.shadowSide = THREE.DoubleSide; sapka(k, o); e?.dispose();
}
let kurNo = 0; const takNo = {};   // yarisan yuklemeler: yalniz son istek gecerli
async function esyaKoy(id, x, y, a = 0, s = {}, sessiz) {
  const u = S.kat.urun.find(q => q.id === id), no = kurNo; if (!u) return null; const tg = u.takim?.gizle[0], tn = tg && (takNo[tg] = (takNo[tg] || 0) + 1); if (u.silik || u.eskiS) { const T = Date.now(); if (u.eskiS) for (const q of S.kat.urun) if (q !== u && q.yerel && aile(q) === aile(u) && !q.eskiS) { q.eskiS = q.yerel.eski = 1; q.yerel.eskiT = T; vtIs('put', q.yerel).catch(() => { }); } u.silik = u.eskiS = u.yerel.silik = u.yerel.eski = 0; vtIs('put', u.yerel).catch(() => { }); } /* geri gelen kayit yeniden gecerli olandir */ const g = (await (mod[id] ||= modelAl(u).catch(e => { delete mod[id]; throw e; }))).clone(true), k = new THREE.Group(), b = new THREE.Box3().setFromObject(g).getSize(new V3());
  if (u.olcu) g.scale.multiply(new V3(u.olcu[0] / Math.max(b.x, 1e-4), u.olcu[2] / Math.max(b.y, 1e-4), u.olcu[1] / Math.max(b.z, 1e-4))); if (u.ters) g.scale.x *= -1; g.updateMatrixWorld(true); const b2 = new THREE.Box3().setFromObject(g), m = b2.getCenter(new V3()); g.position.sub(new V3(m.x, b2.min.y, m.z)); k.add(g);
  k.userData = { id, u, b: b2.getSize(new V3()), pm: { ...s.pm }, z: s.z, el: s.el, t0: sessiz ? s.t : null }; let isik = null;
  g.traverse(o => { if (o.isMesh) { o.receiveShadow = true; o.userData.par = o.material.name; if (u.ham) o.material = o.material.clone(); else { o.material = null; esyaMal(k, o); } if (o.userData.par === 'isik') isik = o; } });
  if (u._g || u.golge) { const q = new THREE.Mesh(new THREE.PlaneGeometry(...(u._g ? u.g : [u.olcu[0] + 1, u.olcu[1] + 1])), new THREE.MeshBasicMaterial({ color: 0, alphaMap: u._g || golgeDoku(u.olcu[0], u.olcu[1], u.golge), transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1 })); q.rotation.x = -Math.PI / 2; if (u.ters) q.scale.x = -1; q.position.y = .003; q.renderOrder = 2; q.raycast = () => { }; k.add(q); k.userData.g = q; }
  if (isik && grp(u) === 'Aydınlatma') { const l = new THREE.PointLight('#ffd2a0', 0, 5, 1.7), c = new THREE.Box3().setFromObject(isik).getCenter(new V3()); l.position.copy(c); l.castShadow = esyaG.children.filter(q => q.userData.lamba?.castShadow).length < 6; l.shadow.mapSize.set(1024, 1024); l.shadow.radius = 5; l.shadow.camera.near = .012; l.shadow.normalBias = .02; l.shadow.autoUpdate = false; k.add(l); k.userData.lamba = l;   // golge: isik duvardan komsu odaya gecmesin
    g.traverse(o => { o.receiveShadow = false; o.castShadow = !!u.tavan && o.userData.par === 'ayak'; }); }
  await dokuBekle(k); if (no !== kurNo || tg && tn !== takNo[tg]) return; if (s.rk) boya(k, s.rk); esyaG.add(k); k.rotation.y = a; koy(k, x, y); if (sessiz && !u.takim && odaBul(x, y)) { k.rotation.y = a; k.position.x = x; k.position.z = -y; } /* kayitli yer oldugu gibi gelsin */ esyaIsik(k); if (!sessiz) { sec(k); kaydet(); } return k;
}
function sapka(k, o) { if (k.userData.lamba && o.userData.par === 'kumas2') { o.material.emissive.set('#ffc98c').multiply(o.material.color); o.material.emissiveIntensity = S.isik === 'gece' ? .9 : 0; } }   // yanan lambanin kumas sapkasi da parlar
function boya(k, c) { k.userData.rk = c; k.traverse(o => { if (o.isMesh && o.material.isMeshStandardMaterial) o.material.color.set(c || '#ffffff'); }); }
function esyaIsik(k) {
  const od = odaBul(k.position.x, -k.position.z), e = S.prob[od] || S.prob.salon, gc = S.isik === 'gece', kat = S.ev.odalar[S.prob[od] ? od : 'salon']?.ek?.[S.isik] ?? 1; if (k.userData.lamba) k.userData.lamba.intensity = gc ? 7 : 0;
  k.traverse(o => { if (o.isMesh && o.material.isMeshStandardMaterial) { if (o.material.envMap !== e) { o.material.envMap = e; o.material.needsUpdate = true; } o.material.envMapIntensity = 1; yamaE(o.material, kat); if (o.material.userData.isima) o.material.emissiveIntensity = gc ? 5 : .4; sapka(k, o); } });
}
// ---- evin kendisi: iki oda arasinda duvarsiz gecit, petekler, duvardaki demirbaslar
const kirp01 = (v, a, b) => Math.max(Math.min(a, b) + .04, Math.min(Math.max(a, b) - .04, v));
function kenarAcik(id, i, x, y) { const p = S.ev.odalar[id].p, [a, b] = p[i], [d, e] = p[(i + 1) % p.length], dik = Math.abs(a - d) < .001; if (dik) { const n = e > b ? -1 : 1; return !!odaBul(a - n * .05, kirp01(y, b, e)); } const n = d > a ? 1 : -1; return !!odaBul(kirp01(x, a, d), b - n * .05); }   // duvarin arkasi hemen baska oda: orada duvar yok
const kutular = {}, kutuAl = b => kutular[b] ||= (() => { const q = new THREE.Box3(); S.birim[b].ag.forEach(o => q.expandByObject(o)); return { b, x0: q.min.x, x1: q.max.x, y0: -q.max.z, y1: -q.min.z, z0: q.min.y, z1: q.max.y }; })();
const petekler = oda => Object.keys(S.birim).filter(b => S.birim[b].oda === oda && /_Petek(_|$)/.test(b) && !S.durum.gizli.includes(b)).map(kutuAl);
const demirbas = oda => Object.keys(S.birim).filter(b => S.birim[b].oda === oda && S.birim[b].tur === 'esya' && !S.durum.gizli.includes(b) && !/Supurgelik|Kartonpiyer|Profil|Civi|Siva|Kablo|Anahtar|Priz|Buat|Pencere|Tavan|Derzi|Delik|Perdelik|Dogalgaz|Zemin|Sarkit|Avize|Fayans/.test(b)).map(kutuAl);
const alcak = oda => Object.keys(S.birim).filter(b => S.birim[b].oda === oda && (S.birim[b].tur === 'kiris' || /Alcak_Tavan/.test(b))).map(kutuAl);   // kiris ve alcak tavan
const bosluk = (() => { let l; return () => l ||= [...(S.ev.pencere || []).map(q => ({ ...q, pen: 1 })), ...S.ev.kapi || []].map(q => { let dik = false, e = 9; for (const { p } of Object.values(S.ev.odalar)) p.forEach(([a, b], i) => { const [c, f] = p[(i + 1) % p.length], v = Math.abs(a - c) < .001, m = v ? Math.abs(q.c[0] - a) : Math.abs(q.c[1] - b), t = v ? q.c[1] : q.c[0], [u, w] = v ? [b, f] : [a, c]; if (t > Math.min(u, w) && t < Math.max(u, w) && m < e) { e = m; dik = v; } }); return { x: q.c[0], y: q.c[1], w: q.w, s: q.s || 0, pen: q.pen, dik }; }); })();   // pencere ve kapilar, duvarin yonuyle
// (x,y) noktasinda, z0-z1 yuksekliginde duvar bos mu
const duvarBos = (oda, i, x, y, z0, z1) => !kenarAcik(oda, i, x, y) && !bosluk().some(q => z1 > q.s + .05 && Math.abs(q.dik ? q.x - x : q.y - y) < .3 && Math.abs(q.dik ? q.y - y : q.x - x) < q.w / 2 + .01);
function uzunDuvar(oda, z0, h) { let en = 0; const p = S.ev.odalar[oda]?.p || []; p.forEach(([a, b], i) => { const [e, f] = p[(i + 1) % p.length], L = Math.hypot(e - a, f - b); let n = 0; for (let t = .025; t < L; t += .05) { n = duvarBos(oda, i, a + (e - a) * t / L, b + (f - b) * t / L, z0, z0 + h) ? n + .05 : 0; en = Math.max(en, n); } }); return en; }
const yari = (k, r = k.rotation.y) => { const c = Math.abs(Math.cos(r)), s = Math.abs(Math.sin(r)), b = k.userData.b; return [(b.x * c + b.z * s) / 2, (b.x * s + b.z * c) / 2]; };
// esya halinin ustundeyse yer golgesini halinin ustune cikar
function golgeler() { const hl = esyaG.children.filter(h => h.userData.u.olcu[2] < .06); for (const k of esyaG.children) { const g = k.userData.g; if (!g) continue; const [a, b] = yari(k); g.visible = (k.userData.zs || 0) < .05; g.position.y = .003 + (hl.includes(k) ? 0 : Math.max(0, ...hl.filter(h => { const [c, d] = yari(h); return Math.abs(h.position.x - k.position.x) < a + c && Math.abs(h.position.z - k.position.z) < b + d; }).map(h => h.userData.u.olcu[2] + .002))); } }
// masa lambasi, vazo, canak lavabo, ocak: altindaki tezgahin ya da masanin ustune oturur
const isinA = new THREE.Raycaster(), nrm = new V3(), ustMu = v => v.face && nrm.copy(v.face.normal).transformDirection(v.object.matrixWorld).y > .9;
const YUMUSAKUST = /^(koltuk|kose|berjer|puf|yatak|sandalye|lounge|b:(bank|ofis|bar|klozet|lavabo|tekne|vazo|masalamba))/, ustOlmaz = o => { const k = esyaKok(o); return k ? k.userData.u.ustune || YUMUSAKUST.test(kok(k.userData.u)) : /Klozet|Lavabo|Batarya|Petek|Kombi|Musluk/.test(o.userData.b?.birim || ''); };
const ustHedef = k => [...S.yuzey.filter(o => o.visible), ...esyaG.children.filter(o => o !== k && !o.userData.u.ustune)];
function ustBul(k, x, y) { // D_.ip: parmagin gosterdigi yuzey; yerinden oynamayan esya kendi yuzeyinde kalir; yoksa 1,35 m altindaki en ust yuzey
  const D_ = k.userData, u = D_.u, ip = D_.ip ?? (D_.zs > .2 && Math.hypot(k.position.x - x, k.position.z + y) < .04 ? D_.zs + (u.gomme ? u.olcu[2] - .008 : 0) : null); isinA.set(new V3(x, ip ? 2.35 : 1.35, -y), new V3(0, -1, 0)); isinA.far = ip ? 2.3 : 1.3; const l = isinA.intersectObjects(ustHedef(k), true); let h = null;
  if (ip) { const q = l.filter(ustMu).map(v => v.point.y).sort((a, b) => Math.abs(a - ip) - Math.abs(b - ip))[0]; if (Math.abs(q - ip) < .15) h = q; } h ??= l.find(v => v.point.y <= 1.35)?.point.y || 0; return h < .25 ? u.yuk || 0 : Math.max(0, h - (u.gomme ? u.olcu[2] - .008 : 0));
}
function tezgahYeri(u, X, Y, oda) { // odada bu esyanin sigacagi en yakin bos tezgah, masa, komodin ustu -> [x, y, aci]
  const O = S.ev.odalar[oda], P = O?.p; if (!P) return null; const xs = P.map(q => q[0]), ys = P.map(q => q[1]), l = [], en = u.yuk ? .6 : .33, kt = Object.keys(S.birim).filter(b => S.birim[b].oda === oda && S.birim[b].tur === 'esya' && !S.durum.gizli.includes(b)).map(kutuAl).filter(q => q.z1 > en && q.z0 < 1.1 && q.x1 - q.x0 > .1 && q.y1 - q.y0 > .1), ek = esyaG.children.filter(o => o.userData.oda === oda && !o.userData.u.tavan), hedef = [...kt.flatMap(q => S.birim[q.b].ag), ...ek], yakin = (x, y) => kt.some(q => x > q.x0 && x < q.x1 && y > q.y0 && y < q.y1) || ek.some(o => { const [a, b] = yari(o); return Math.abs(o.position.x - x) < a && Math.abs(-o.position.z - y) < b; }), bak = (x, y) => { isinA.set(new V3(x, 1.35, -y), new V3(0, -1, 0)); isinA.far = 1.2; const v = isinA.intersectObjects(hedef, true)[0]; return !v || ustOlmaz(v.object) ? 0 : v.point.y; };
  for (let x = Math.min(...xs) + .05; x < Math.max(...xs); x += .1) for (let y = Math.min(...ys) + .05; y < Math.max(...ys); y += .1) if (yakin(x, y) && odaBul(x, y) === oda) l.push([x, y, Math.hypot(x - X, y - Y)]); l.sort((a, b) => a[2] - b[2]); const w = u.olcu[0] * .47, d = Math.min(u.olcu[1] * .47, .26), us = esyaG.children.filter(o => o.userData.u.ustune);
  const tam = (x, y, h, dn) => { for (let i = -1; i <= 1; i++) for (let j = -1; j <= 1; j++) { const [a, b] = dn ? [j * d, i * w] : [i * w, j * d]; if ((i || j) && Math.abs(bak(x + a, y + b) - h) > .012) return false; } return true; };
  for (const yn of [0, 1]) for (const [x, y] of l) {   // once sirti duvara donuk, olmazsa her yone
    const h = bak(x, y); if (h < en || h > 1.1 || us.some(o => { const [a, b] = yari(o); return Math.abs(o.position.x - x) < a + w * .8 && Math.abs(-o.position.z - y) < b + d * .8; })) continue; const dv = duvarYonu(oda, x, y), sira = yn || !dv ? [true, false] : [dv.dik];
    for (const dn of sira) if (tam(x, y, h, dn)) { const uy = dv && dv.dik === dn ? dv : null; let q = [x, y]; if (uy && u.gomme) { let a = 0, b = 0; const nx = uy.dik ? uy.n : 0, ny = uy.dik ? 0 : uy.n; while (a < .6 && Math.abs(bak(x + nx * (a + .02), y + ny * (a + .02)) - h) < .012) a += .02; while (b < .6 && Math.abs(bak(x - nx * (b + .02), y - ny * (b + .02)) - h) < .012) b += .02; q = [x + nx * (a - b) / 2, y + ny * (a - b) / 2]; } return [...q, uy ? uy.a : dn ? Math.PI / 2 : 0]; }   // ocak tezgahin ortasina
  } return null;
}
const duvarYonu = (oda, x, y) => { let e = .8, r = null; const p = S.ev.odalar[oda].p; p.forEach(([a, b], i) => { const [d, f] = p[(i + 1) % p.length], dik = Math.abs(a - d) < .001, t = dik ? y : x, [u, w] = dik ? [b, f] : [a, d], n = dik ? f > b ? -1 : 1 : d > a ? 1 : -1, m = (dik ? x - a : y - b) * n; if (t > Math.min(u, w) - .02 && t < Math.max(u, w) + .02 && m >= -.02 && m < e) { e = m; r = { dik, n, m, a: dik ? n > 0 ? Math.PI / 2 : -Math.PI / 2 : n > 0 ? Math.PI : 0 }; } }); return r; };   // en yakin duvar ve ona sirtini veren aci
const ustundeki = k => { const [a, b] = yari(k), t = (k.userData.zs || 0) + k.userData.b.y; return esyaG.children.filter(o => o !== k && o.userData.u.ustune && o.userData.z == null && o.userData.zs > .2 && o.userData.zs < t + .05 && Math.abs(o.position.x - k.position.x) < a && Math.abs(o.position.z - k.position.z) < b); };
// masa donunce, buyuyunce, yukselince ustundekiler de onunla gider
const ustler = k => ustundeki(k).map(o => { const r = k.rotation.y, x = o.position.x - k.position.x, z = o.position.z - k.position.z, c = Math.cos(r), s = Math.sin(r); return { o, x: x * c - z * s, z: x * s + z * c, a: o.rotation.y - r, b: k.userData.b }; });
const ustKoy = (l, k) => { for (const { o, x, z, a, b } of l) { let X = o.position.x, Y = -o.position.z; if (k) { const r = k.rotation.y, c = Math.cos(r), s = Math.sin(r), p = x * k.userData.b.x / b.x, q = z * k.userData.b.z / b.z; X = k.position.x + p * c + q * s; Y = -(k.position.z - p * s + q * c); o.rotation.y = a + r; } o.userData.zs = 0; o.userData.t0 = null; if (k) { o.userData.ip = k.userData.zs + k.userData.b.y; k.updateMatrixWorld(true); } koy(o, X, Y); delete o.userData.ip; esyaIsik(o); } };
function koy(k, x, y) {
  // odanin icinde tut; duvara 7 cm'den yakinsa yasla (dolap gibi esyalar yuzunu odaya doner); yanindaki esyaya yapistir
  if (k.userData.u.takim) { const [a, b, c] = k.userData.u.takim.yer; k.position.set(a, c, -b); k.rotation.y = 0; k.userData.oda = odaBul(a, b); k.userData.zs = c; if (k === S.secili) (k.updateMatrixWorld(true), halka.box.setFromObject(k.children[0])); return; }
  const D_ = k.userData, id = odaBul(x, y) || D_.oda || odaYakin(x, y); if (!id) { k.position.set(x, D_.z || 0, -y); return; } D_.oda = id; const p = S.ev.odalar[id].p, serbest = YUMUSAK.includes(grp(D_.u)) && !asiliMi(k), as = D_.u.yuk && !D_.u.ustune || kok(D_.u).startsWith('perde'); let yas = [0, 0], eni = -1, enm = .8; const z0 = D_.z ?? (D_.u.yuk || 0), pt = D_.u.olcu[2] > .06 && !D_.u.tavan && !D_.u.ustune && !kok(D_.u).startsWith('perde') ? petekler(id).filter(q => q.z1 > z0 + .02 && q.z0 < z0 + D_.b.y - .02) : [];
  if (as) p.forEach(([a, b], i) => { if (kenarAcik(id, i, x, y)) return; const [d, e] = p[(i + 1) % p.length], dik = Math.abs(a - d) < .001, u = dik ? y : x, m = dik ? (x - a) * (e > b ? -1 : 1) : (y - b) * (d > a ? 1 : -1); if (u > Math.min(dik ? b : a, dik ? e : d) - .05 && u < Math.max(dik ? b : a, dik ? e : d) + .05 && m > -.4 && m < enm && Math.abs(dik ? e - b : d - a) > D_.b.x * .8) { enm = m; eni = i; } });   // asilan esya en yakin duvara gider
  for (let tur = 0; tur < 2; tur++) {
    let [hx, hy] = yari(k), don = null;
    for (let i = 0; i < p.length; i++) {
      const [a, b] = p[i], [d, e] = p[(i + 1) % p.length], dik = Math.abs(a - d) < .001, acik = kenarAcik(id, i, x, y), yap = acik ? 0 : i === eni ? 2 : kok(D_.u).startsWith('perde') || D_.u.gomme ? 0 : .07, pay = i === eni && kok(D_.u).startsWith('perde') ? .09 : pt.reduce((v, q) => { const g = dik ? q.y1 > y - hy + .02 && q.y0 < y + hy - .02 ? e > b ? a - q.x0 : q.x1 - a : 0 : q.x1 > x - hx + .02 && q.x0 < x + hx - .02 ? d > a ? q.y1 - b : b - q.y0 : 0; return g > 0 && g < .3 ? Math.max(v, g + .01) : v; }, 0), D = v => { don = i === eni ? v : don ?? v; };
      if (Math.hypot(a - d, b - e) < .1) continue;   // duvardaki birkac santimlik dis: yanindaki uzun kenarlar zaten tutuyor
      if (Math.abs(a - d) < .001) { if (y + hy > Math.min(b, e) + .02 && y - hy < Math.max(b, e) - .02) { const n = e > b ? -1 : 1, m = (x - a) * n; if (m < hx + pay + yap && m > -.4) { x = a + n * (hx + pay); if (!acik) { yas[0] = n; D(n > 0 ? Math.PI / 2 : -Math.PI / 2); } } } }
      else if (x + hx > Math.min(a, d) + .02 && x - hx < Math.max(a, d) - .02) { const n = d > a ? 1 : -1, m = (y - b) * n; if (m < hy + pay + yap && m > -.4) { y = b + n * (hy + pay); if (!acik) { yas[1] = n; D(n > 0 ? Math.PI : 0); } } }
    }
    if (don === null || serbest || D_.el || eni < 0 && yas[0] && yas[1] || Math.abs(Math.sin((k.rotation.y - don) / 2)) < .01) break; k.rotation.y = don; { const [a, b] = yari(k); x += yas[0] * (a - hx); y += yas[1] * (b - hy); }   // donunce de duvara degsin
  }
  if (D_.u.olcu[2] > .06 && !D_.u.ustune) { const [hx, hy] = yari(k); for (const o of esyaG.children) { if (o === k || o.userData.u.olcu[2] < .06 || o.userData.u.ustune) continue; const [ox, oy] = yari(o), X = o.position.x, Y = -o.position.z;
    if (!yas[0] && Math.abs(y - Y) < hy + oy - .03) for (const h of [X + ox + hx, X - ox - hx]) if (Math.abs(x - h) < .07) x = h;
    if (!yas[1] && Math.abs(x - X) < hx + ox - .03) for (const h of [Y + oy + hy, Y - oy - hy]) if (Math.abs(y - h) < .07) y = h; } }
  const tv = S.ev.odalar[id].h || 2.6, z = D_.z ?? (D_.u.tavan ? tv - D_.b.y : D_.u.ustune ? D_.t0 ?? ustBul(k, x, y) : D_.u.yuk || 0); D_.t0 = null; D_.zs = Math.min(z, Math.max(0, tv - D_.b.y)); k.position.set(x, D_.zs, -y); if (D_.lamba) D_.lamba.shadow.needsUpdate = true; golgeler(); if (k === S.secili) (k.updateMatrixWorld(true), halka.box.setFromObject(k.children[0]));
}
function sec(k, par) { S.secili = k; S.yz = null; halka.visible = !!k; if (k) { (k.updateMatrixWorld(true), halka.box.setFromObject(k.children[0])); esyaPanel(k, par); } }
function dondur(d) { const k = S.secili; if (!k) return; gecmisEkle(); const us = ustler(k); k.userData.el = 1; k.rotation.y += d * Math.PI / 180; koy(k, k.position.x, -k.position.z); ustKoy(us, k); kaydet(); }
function sil() { const k = S.secili; if (!k) return; gecmisEkle(); const us = ustler(k); esyaG.remove(k); ustKoy(us); if (k.userData.u.takim) S.durum.gizli.filter(b => k.userData.u.takim.gizle.some(g => new RegExp(g).test(b))).forEach(b => gizle(b, false)); kapat(); kaydet(); }
const cm = v => Math.round(v * 100), kopyaDurum = k => ({ pm: { ...k.userData.pm }, z: k.userData.z, el: k.userData.el, rk: k.userData.rk, t: k.userData.u.ustune ? k.userData.zs : undefined });
async function kopyala() { const k = S.secili; if (!k) return; gecmisEkle(); const r = k.rotation.y, { b, oda } = k.userData, x = k.position.x, y = -k.position.z, c = Math.cos(r), s = Math.sin(r), nok = (p, q) => [x + c * p + s * q, y + s * p - c * q], ic = (p, q) => odaBul(...nok(p, q)) === oda, bos = ([X, Y]) => !esyaG.children.some(o => o !== k && Math.hypot(o.position.x - X, -o.position.z - Y) < .2);
  const [X, Y] = [[b.x, 0], [-b.x, 0], ...(asiliMi(k) ? [] : [[0, b.z], [0, -b.z]])].filter(([p, q]) => ic(p * 1.45, q * 1.45)).map(v => nok(...v)).find(bos) || [.3, -.3, .6, -.6, .9, -.9].filter(f => ic(f + Math.sign(f) * b.x * .45, 0)).map(f => nok(f, 0)).find(bos) || nok(x > S.ev.odalar[oda].m[0] === c > 0 ? -.3 : .3, 0); await esyaKoy(k.userData.id, X, Y, r, kopyaDurum(k)); }
const kartMal = (m, on, tik) => el('button', { className: 'kart' + (on ? ' on' : ''), onclick: tik }, el('i', { style: m.d ? `background-image:url(${yol(m.d)});${m.c ? `background-color:${m.c};background-blend-mode:multiply` : ''}` : `background:${m.c}` }), el('span', { textContent: m.ad }));
function esyaPanel(k, par) {
  const u = k.userData.u, b = k.userData.b, ps = Object.entries(u.parca || {}).filter(([n]) => { let v = false; k.traverse(o => { v ||= o.userData.par === n; }); return v; }); if (!ps.some(([n]) => n === par)) par = ps[0]?.[0]; const p = u.parca?.[par], su = par && (k.userData.pm[par] || u.pm?.[par] || malBul(p.mal)), grup = {}; if (p) S.kat.malzeme.filter(m => m.sinif.includes(p.sinif) || m.id === p.mal).forEach(m => (grup[m.grup] ||= []).push(m));
  const uyg = t => { gecmisEkle(); k.userData.pm[par] = t; k.traverse(o => { if (o.isMesh && o.userData.par === par) esyaMal(k, o); }); esyaIsik(k); kaydet(); const y = $('#panel .ic').scrollTop; esyaPanel(k, par); $('#panel .ic').scrollTop = y; };
  panel(u.ad, [u.yerel && el('div', { className: 'sat' }, el('button', { textContent: 'Ölçüsünü düzelt', onclick: () => esyaDuzelt(k) }), el('button', { textContent: 'Listeden de sil', onclick: () => kendiSil(u) })), el('p', { textContent: `En ${cm(b.x)}, derinlik ${cm(b.z)}, yükseklik ${cm(b.y)} cm.${u.takim ? '' : ' Sürükleyerek taşı, duvara yaklaşınca yaslanır.'}` }), u.not && el('p', { textContent: u.not }), /^https?:/.test(u.yerel?.url || '') && !/yapistirilan/.test(u.yerel.url) && el('p', { className: 'alt' }, u.yerel.fiyat ? u.yerel.fiyat + ' · ' : '', el('a', { href: u.yerel.url, target: '_blank', rel: 'noopener noreferrer', textContent: 'Ürün sayfası' })),
    !u.takim && el('div', { className: 'sat' }, el('button', { textContent: '↺ 15°', onclick: () => dondur(15) }), el('button', { textContent: '90°', onclick: () => dondur(90) }), el('button', { textContent: '↻ 15°', onclick: () => dondur(-15) })),
    el('div', { className: 'sat' }, u.takim ? '' : el('button', { textContent: 'Kopyala', onclick: kopyala }), el('button', { textContent: 'Kaldır', onclick: sil })),
    !u.takim && el('div', { className: 'sat' }, el('label', {}, 'Yerden yükseklik', el('input', { type: 'range', min: 0, max: 220, step: 5, value: cm(k.userData.zs), oninput: e => { if (!e.target.b) { e.target.b = 1; gecmisEkle(); } const us = ustler(k); k.userData.z = e.target.value / 100; koy(k, k.position.x, -k.position.z); ustKoy(us, k); }, onchange: e => { e.target.b = 0; kaydet(); } }))),
    ps.length > 1 && el('div', { className: 'sekme' }, ...ps.map(([n, q]) => el('button', { className: n === par ? 'on' : '', textContent: q.ad, onclick: () => esyaPanel(k, n) }))), ps.length === 1 && !grup[p.ad] && el('h3', { textContent: p.ad }),
    ...Object.entries(grup).flatMap(([g, l]) => [el('h3', { textContent: g }), el('div', { className: 'izg' }, ...l.map(m => kartMal(m, su?.id === m.id, () => uyg(m))))]),
    p && el('div', { className: 'sat' }, el('label', {}, 'Kendi rengin', el('input', { type: 'color', value: su?.c || '#ffffff', onchange: e => uyg({ ...(['kumas', 'hali'].includes(p.sinif) ? su : { r: su?.r ?? .4, cc: su?.cc }), id: 'renk' + e.target.value, ad: 'Kendi rengin', c: e.target.value }) })))]);
}
// eklenen esya panelin arkasinda ya da kadrajin disinda kaldiysa bakisi ona cevir
function goster(k) {
  if (!k || ustten) return k; const c = new THREE.Box3().setFromObject(k.children[0]).getCenter(new V3()), dar = innerWidth <= 760, a = dar || $('#panel').hidden ? 0 : 344 / innerWidth, q = (kam.updateMatrixWorld(), c.clone().project(kam)); const qy = q.y - 2 * kam.view.offsetY / innerHeight; if (q.z < 1 && q.x > -.85 && q.x < .85 - 2 * a && qy < .8 && qy > (dar ? -.2 : -.8)) return k;   // dar: panel alt yariyi kaplar
  const v = c.sub(kam.position), y0 = yaw, p0 = pit; let y1 = Math.atan2(-v.x, -v.z) - Math.atan(a * Math.tan(kam.fov * Math.PI / 360) * kam.aspect); y1 = y0 + Math.atan2(Math.sin(y1 - y0), Math.cos(y1 - y0)); const p1 = Math.max(-1.1, Math.min(.8, Math.atan2(v.y, Math.hypot(v.x, v.z)))), t0 = performance.now(), ad = () => { if (bas || ustten || S.secili !== k) return; const t = Math.min(1, (performance.now() - t0) / 450), e = t * t * (3 - 2 * t); yaw = y0 + (y1 - y0) * e; pit = p0 + (p1 - p0) * e; if (t < 1) requestAnimationFrame(ad); else cv._s = 0; }; ad(); return k;
}
const ekle = async u => goster(await ekleYer(u));
async function ekleYer(u) {
  gecmisEkle(); if (u.takim) { for (const b of Object.keys(S.birim)) if (u.takim.gizle.some(g => new RegExp(g).test(b))) gizle(b, true); for (const e of [...esyaG.children]) if (e.userData.u.takim && e.userData.u.takim.gizle[0] === u.takim.gizle[0]) esyaG.remove(e); return esyaKoy(u.id, u.takim.yer[0], u.takim.yer[1], 0); }
  if (kok(u).startsWith('perde')) {   // perde dogrudan odadaki bos pencereye gider
    const o = ustten ? 'salon' : odaBul(kam.position.x, -kam.position.z), w = (S.ev.pencere || []).filter(q => q.o === o && !esyaG.children.some(k => kok(k.userData.u).startsWith('perde') && Math.hypot(k.position.x - q.c[0], -k.position.z - q.c[1]) < .7)).sort((a, b) => b.w - a.w)[0]; if (w) { const c = S.ev.odalar[o].m, l = Math.hypot(c[0] - w.c[0], c[1] - w.c[1]); const z = u.yerel ? (w.s ?? .9) + 1.42 - u.olcu[2] : 0; return esyaKoy(u.id, w.c[0] + (c[0] - w.c[0]) / l * .12, w.c[1] + (c[1] - w.c[1]) / l * .12, 0, z > .05 ? { z } : {}); } }
  const d = new V3(0, 0, -1).applyAxisAngle(new V3(0, 1, 0), yaw), p = ustten ? B(...S.ev.odalar.salon.m) : kam.position; let m = u.yuk ? 9 : ustten ? 0 : 3.2;   // asilan esya bakilan duvara gider
  if (u.ustune) { let hx = p.x + d.x * 1.6, hy = -(p.z + d.z * 1.6), od = odaBul(p.x, -p.z); if (!ustten) for (const [a, b] of [[0, 0], [0, -.2], [0, -.4], [-.25, -.2], [.25, -.2], [-.4, -.35], [.4, -.35], [0, -.6]]) { kam.updateMatrixWorld(); fare.set(a, b); ray.setFromCamera(fare, kam); const v = vur(), h = v?.point, k = h && esyaKok(v.object), rf = k && kok(k.userData.u) === 'b:raf'; if (h && h.y > .3 && h.y < (rf ? 2.1 : 1.3) && v.distance < 4.5 && ustMu(v) && !ustOlmaz(v.object)) { if (rf && u.olcu[1] < k.userData.b.z * 1.3) { const y = await esyaKoy(u.id, h.x, -h.z, k.rotation.y, {}, true); if (!y) return; y.userData.ip = h.y; koy(y, h.x, -h.z); delete y.userData.ip; esyaIsik(y); sec(y); kaydet(); return y; } hx = h.x; hy = -h.z; od = odaBul(hx, hy) || od; break; } }   // bakilan masanin, tezgahin, rafin ustune
    const y = tezgahYeri(u, hx, hy, od); if (y) return esyaKoy(u.id, y[0], y[1], y[2]); }
  const od = odaBul(p.x, -p.z) || odaBul(p.x + d.x * .3, -(p.z + d.z * .3)) || odaYakin(p.x, -p.z); while (m > .3 && odaBul(p.x + d.x * m, -(p.z + d.z * m)) !== od) m -= .15; let X = p.x + d.x * m, Y = -(p.z + d.z * m);
  if (u.yuk) [X, Y] = duvarYeri(u, X, Y, null, !ustten) || [X, Y];
  else if (u.olcu[2] > .06 && !u.tavan) { const [x, y, a] = yerBul(u, X, Y, Math.round(yaw / (Math.PI / 2)) * Math.PI / 2); return esyaKoy(u.id, x, y, a); }
  return esyaKoy(u.id, X, Y, Math.round(yaw / (Math.PI / 2)) * Math.PI / 2);
}
function doluMu(u, haric) { const z0 = u.yuk || 0; return (x, y) => u.yuk && [...S.ev.pencere || [], ...S.ev.kapi || []].some(q => Math.hypot(q.c[0] - x, q.c[1] - y) < (q.w + u.olcu[0]) / 2 && z0 + u.olcu[2] > (q.s || 0) + .05) || u.olcu[2] > .06 && esyaG.children.some(o => { const h = o.userData.zs || 0; if (o === haric || o.userData.u.olcu[2] < .06 || o.userData.u.takim || h + o.userData.b.y < z0 + .01 || !u.tavan && h > z0 + u.olcu[2]) return false; const [a, b] = yari(o), r = Math.max(u.olcu[0], u.olcu[1]) / 2 * .9; return Math.abs(o.position.x - x) < a + r && Math.abs(-o.position.z - y) < b + r; }); }
// asilan esya: pencere, kapi, gecit, evin demirbasi ve baska esyanin ustune gelmeyen en yakin duvar yeri
function duvarYeri(u, X, Y, haric, gor) {
  const dolu = doluMu(u, haric), o = odaBul(X, Y), P = S.ev.odalar[o]?.p || [], z0 = u.yuk || 0, z1 = z0 + u.olcu[2], db = [...demirbas(o), ...alcak(o)].filter(q => q.z1 > z0 + .03 && q.z0 < z1 - .03), l = [];
  P.forEach(([a, b], i) => { const [e, f] = P[(i + 1) % P.length], L = Math.hypot(e - a, f - b), w = u.olcu[0] / 2 + .03, dik = Math.abs(a - e) < .001, n = dik ? [f > b ? -1 : 1, 0] : [0, e > a ? 1 : -1]; for (let t = w; t <= L - w; t += .1) { const nok = t => [a + (e - a) * t / L, b + (f - b) * t / L], [x, y] = nok(t); if (![-1, -.5, 0, .5, 1].every(k => duvarBos(o, i, ...nok(t + k * u.olcu[0] / 2), z0, z1))) continue; const q = [x + n[0] * .12, y + n[1] * .12], h = dik ? [u.olcu[1], u.olcu[0] / 2] : [u.olcu[0] / 2, u.olcu[1]], c = db.some(k => k.x1 > x - h[0] + .02 && k.x0 < x + h[0] - .02 && k.y1 > y - h[1] + .02 && k.y0 < y + h[1] - .02); if (odaBul(...q) === o && !dolu(...q)) l.push([...q, c ? 5 : 0]); } });
  l.sort((a, b) => Math.hypot(a[0] - X, a[1] - Y) + a[2] - Math.hypot(b[0] - X, b[1] - Y) - b[2]);
  if (gor) for (const q of l.slice(0, 50)) { const h = new V3(q[0], z0 + u.olcu[2] / 2, -q[1]), y = h.clone().sub(kam.position); isinA.set(kam.position, y.clone().normalize()); isinA.far = y.length() - .1; if (!isinA.intersectObjects(esyaG.children, true)[0]) return q; }   // baska esyanin arkasinda kalmasin
  return l[0];
}
// yere konan esya: once bakilan yer; orasi doluysa (esya, kapi onu, gecit, pencere, dolap, petek) odanin en uygun yeri
function yerBul(u, X, Y, a) {
  const oda = odaBul(X, Y); if (!oda) return [X, Y, a]; const k = { position: new V3(), rotation: { y: a }, userData: { u: { ...u, ustune: 0 }, b: new V3(u.olcu[0], u.olcu[2], u.olcu[1]) } }, D_ = k.userData, P = S.ev.odalar[oda].p, h = u.olcu[2], kp = kam.position, sirt = !/^(masa|yuvarlak|sehpa|sandalye|puf|b:(yuvarlak|ofis|bar|kutu|vazo))/.test(kok(u)), en = S.ev.engel || [], al = alcak(oda).filter(q => q.z0 < h && (q.x1 - q.x0 < .6 || q.y1 - q.y0 < .6));
  const esya = esyaG.children.filter(o => o.userData.u.olcu[2] > .06 && !o.userData.u.ustune && !o.userData.u.takim && (o.userData.zs || 0) < h).map(o => [o.position.x, -o.position.z, ...yari(o)]), bos = bosluk().filter(q => !q.pen || h > q.s + .05), gc = P.map((q, i) => [q, P[(i + 1) % P.length], i]).flatMap(([[a, b], [e, f], i]) => { const L = Math.hypot(e - a, f - b), r = []; for (let t = .1; t < L; t += .2) { const x = a + (e - a) * t / L, y = b + (f - b) * t / L; if (kenarAcik(oda, i, x, y)) r.push([x, y]); } return r; });
  const puan = (x, y) => { k.rotation.y = a; D_.oda = D_.zs = undefined; koy(k, x, y); if (D_.oda !== oda) return 99; const [hx, hy] = yari(k), px = k.position.x, py = -k.position.z, carp = (X, Y, a, b, p = .04) => Math.abs(px - X) < hx + a - p && Math.abs(py - Y) < hy + b - p; let c = 0;
    for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) if (odaBul(px + i * (hx - .03), py + j * (hy - .03)) !== oda) c += 4;
    for (const [X, Y, a, b] of esya) if (carp(X, Y, a, b)) c += 6; for (const { k: q, b } of en) if (!S.durum.gizli.includes(b) && !/Dogramasi/.test(b) && carp((q[0] + q[2]) / 2, (q[1] + q[3]) / 2, (q[2] - q[0]) / 2, (q[3] - q[1]) / 2)) c += 4;
    if (h > .5) for (const { k: q, b } of en) if (/Petek/.test(b) && !S.durum.gizli.includes(b) && carp((q[0] + q[2]) / 2, (q[1] + q[3]) / 2, (q[2] - q[0]) / 2 + .15, (q[3] - q[1]) / 2 + .15)) c += h > 1.3 ? 1.5 : .6; for (const q of al) if (carp((q.x0 + q.x1) / 2, (q.y0 + q.y1) / 2, (q.x1 - q.x0) / 2, (q.y1 - q.y0) / 2)) c += 3; for (const q of bos) { const r = q.pen ? h > 1.3 ? .55 : .12 : .5, w = q.w / 2; if (carp(q.x, q.y, q.dik ? r : w, q.dik ? w : r, 0)) c += q.pen ? h > 1.3 ? 4.5 : 1.5 : 5; } if (gc.some(([X, Y]) => carp(X, Y, .35, .1, 0))) c += 5; if (carp(kp.x, -kp.z, .25, .25)) c += 3;
    if (sirt) { const r = k.rotation.y, bx = px - Math.sin(r) * (u.olcu[1] / 2 + .2), by = py + Math.cos(r) * (u.olcu[1] / 2 + .2); if (odaBul(bx, by) === oda) c += .9; } return c; };
  let c = puan(X, Y); if (c < 1) return [k.position.x, -k.position.z, k.rotation.y]; let iyi = [c, k.position.x, -k.position.z, k.rotation.y]; const xs = P.map(q => q[0]), ys = P.map(q => q[1]), yo = Math.atan2(-Math.sin(yaw), Math.cos(yaw));
  for (let x = Math.min(...xs) + .1; x < Math.max(...xs); x += .2) for (let y = Math.min(...ys) + .1; y < Math.max(...ys); y += .2) { if (odaBul(x, y) !== oda) continue; const q = puan(x, y), px = k.position.x, py = -k.position.z, dx = px - kp.x, dy = py + kp.z, l = Math.hypot(dx, dy), ac = ustten ? 0 : Math.abs(Math.atan2(Math.sin(Math.atan2(dx, dy) - yo), Math.cos(Math.atan2(dx, dy) - yo))), t = q + Math.hypot(px - X, py - Y) * .35 + Math.max(0, ac - .5) * .5 + (ustten ? 0 : Math.max(0, .9 + Math.max(u.olcu[0], h) * .6 - l) * .9 + (sirt ? Math.max(0, .4 - (-dx * Math.sin(k.rotation.y) + dy * Math.cos(k.rotation.y)) / (l || 1)) * 1.2 : 0)); if (t < iyi[0]) iyi = [t, px, py, k.rotation.y]; }
  return iyi.slice(1);
}
let esyaGrup = null;
$('#esya').onclick = () => {
  sec(null); const g = {}; S.kat.urun.forEach(u => u.yerel || (g[u.grup] ||= []).push(u)); g[KENDI] = kendiListe(); const ad = Object.keys(g); if (!g[esyaGrup]) esyaGrup = ad[0];
  panel('Eşya ekle', [el('h3', { textContent: 'İnternette beğendiğin ürün' }), linkKutu(), el('h3', { textContent: 'Zemin, duvar ve kapılar' }), el('div', { className: 'sat uclu' }, el('button', { textContent: 'Fotoğraftan döşe', onclick: () => dosP().foto(null) }), el('button', { textContent: 'Fotoğraftan kapı', onclick: () => kapiP().onuneFoto() }), el('button', { textContent: 'Kapı modelleri', onclick: () => kapiP().onune() })), el('h3', { textContent: 'Hazır eşyalar' }), el('p', { textContent: ad.length ? 'Seçtiğin eşya önüne gelir, sonra sürükleyip yerleştir.' : 'Henüz eşya yok.' }), (() => { const o = odaBul(kam.position.x, -kam.position.z), l = Object.keys(S.ev.sokul?.[o] || {}).filter(b => !S.durum.gizli.includes(b)); return !ustten && l.length ? el('div', { className: 'sat' }, el('button', { textContent: `${S.ev.odalar[o].ad}: eskileri topluca kaldır (${l.length})`, onclick: () => { gecmisEkle(); l.forEach(b => gizle(b, true)); kaydet(); $('#esya').click(); } })) : ''; })(),
    el('div', { className: 'sekme' }, ...ad.map(a => el('button', { className: a === esyaGrup ? 'on' : '', textContent: a, onclick: () => { esyaGrup = a; $('#esya').click(); } }))),
    esyaGrup === KENDI && S.vtHata && el('p', { className: 'uyari', textContent: 'Kendi eşyaların şu an açılamadı, silinmediler. Sayfayı yenile.' }), esyaGrup === KENDI && el('div', { className: 'sat' }, el('button', { textContent: '+ Linksiz ekle, ölçüyü elle yaz', onclick: kendiForm })),
    ad.length && el('div', { className: 'izg iki' }, ...g[esyaGrup].map(u => el('button', { className: 'kart', onclick: async () => { ekle.s = 1; try { await ekle(u); } finally { setTimeout(() => ekle.s = 0, 350); } } }, el('i', { style: u.yerel ? `background:${u.resim ? '#e9e7e3' : u.yerel.renk || '#e9e7e3'} ${u.resim ? `url(${u.resim})` : ''} center/contain no-repeat` : `background:#e9e7e3 url(${D + u.resim}) center/92% no-repeat` }), el('span', { textContent: u.ad })))),
    S.durum.gizli.length && el('h3', { textContent: 'Kaldırdıkların' }), ...S.durum.gizli.map(b => el('div', { className: 'sat' }, el('button', { textContent: 'Geri getir: ' + guzel(b), onclick: () => { gecmisEkle(); gizle(b, false); kaydet(); $('#esya').click(); } })))]);
};
// katalog resmi (scripts/kucuk_resim.mjs kullanir)
async function kucukResim(id) {
  const { RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js'), sc = new THREE.Scene(), env = kucukResim.e ||= pm.fromScene(new RoomEnvironment(), .03).texture, u = S.kat.urun.find(q => q.id === id), k = await esyaKoy(id, S.ev.odalar.salon.m[0], S.ev.odalar.salon.m[1], 0, {}, true); esyaG.remove(k); k.position.set(0, 0, 0); k.rotation.y = 0; sc.add(k); if (k.userData.g) k.userData.g.visible = true;
  k.traverse(o => { if (o.isMesh && o.material.isMeshStandardMaterial) { o.material.envMap = env; o.material.envMapIntensity = 1.0; yamaE(o.material, 1); } }); const L = new THREE.DirectionalLight('#fff', 1.4); L.position.set(2, 4, 3); sc.add(L);
  const c = new THREE.PerspectiveCamera(24, 1, .05, 60), b = k.userData.b, yon = u.takim ? new V3(.75, .5, u.id.includes('mutfak') ? -1 : 1).normalize() : new V3(.62, b.y > 1.2 * Math.max(b.x, b.z) ? .25 : .52, 1).normalize(), bx = new THREE.Box3().setFromObject(k.children[0]), m = bx.getCenter(new V3()); let r = 0; c.position.copy(m).addScaledVector(yon, 1); c.lookAt(m); c.updateMatrixWorld();
  for (let i = 0; i < 8; i++) { const q = new V3(i & 1 ? bx.max.x : bx.min.x, i & 2 ? bx.max.y : bx.min.y, i & 4 ? bx.max.z : bx.min.z).applyMatrix4(c.matrixWorldInverse), t = Math.tan(12 * Math.PI / 180) * .94; r = Math.max(r, Math.max(Math.abs(q.x), Math.abs(q.y)) / t + q.z + 1); } c.position.copy(m).addScaledVector(yon, r); c.updateMatrixWorld();
  const rt = new THREE.WebGLRenderTarget(768, 768, { samples: 4, type: THREE.HalfFloatType }), cv2 = document.createElement('canvas'), es = [R.getSize(new THREE.Vector2()), R.getPixelRatio(), R.toneMappingExposure]; R.setAnimationLoop(null); R.setPixelRatio(1); R.setSize(512, 512, false); R.toneMappingExposure = 1.05; R.setClearColor('#e9e7e3', 1); R.render(sc, c); cv2.width = cv2.height = 384; cv2.getContext('2d').drawImage(cv, 0, 0, 384, 384); rt.dispose(); return cv2.toDataURL('image/webp', .86);
}

// ------------------------------------------------------------ kayit, geri al, secenekler
const topla = () => ({ yuzey: { ...S.durum.yuzey }, gizli: [...S.durum.gizli], esya: esyaG.children.map(k => ({ id: k.userData.id, x: +k.position.x.toFixed(3), y: +(-k.position.z).toFixed(3), a: +k.rotation.y.toFixed(4), ...kopyaDurum(k) })).concat(S.eksik || []), ...KAPI.durum(), ...PRIZ.durum(), ...(S.durum.yeni ? { yeni: 1 } : {}) });
const kaydet = () => { golgeler(); try { localStorage.setItem('ev3d', JSON.stringify(topla())); } catch { } };
const gecmisEkle = () => { S.gecmis.push(JSON.stringify(topla())); if (S.gecmis.length > 60) S.gecmis.shift(); $('#geri').disabled = false; };
async function durumKur(d) { const no = ++kurNo; S.eksik = []; const yd = !!d.yeni !== !!S.durum.yeni; S.durum.yeni = d.yeni ? 1 : 0;
  for (const o of S.yuzey) { const y = d.yuzey?.[o.userData.anahtar], v = S.durum.yuzey[o.userData.anahtar]; if (y || v || yd && YEN()?.yuzey?.[o.userData.anahtar]) uygula(o, y || null); }
  for (const b of [...S.durum.gizli]) gizle(b, false); (d.gizli || []).forEach(b => gizle(b, true)); tadilatKur(); KAPI.durumKur(d); PRIZ.durumKur(d); esyaG.clear(); sec(null);
  for (const e of d.esya || []) { try { if (await esyaKoy(e.id, e.x, e.y, e.a, e, true) === null && no === kurNo) S.eksik.push(e); } catch { if (no === kurNo) S.eksik.push(e); } if (no !== kurNo) return; } kaydet();
}
$('#geri').onclick = async () => { const g = S.gecmis.pop(); $('#geri').disabled = !S.gecmis.length; if (g) { await durumKur(JSON.parse(g)); $('#panel').hidden = true; } };
const depo = () => { try { return JSON.parse(localStorage.getItem('ev3d-secenek')) || []; } catch { return []; } }, depoY = l => { try { localStorage.setItem('ev3d-secenek', JSON.stringify(l)); } catch { alert('Tarayıcı bu seçeneği kaydedemedi.'); } };
const kucuk = () => { ciz(); const c = document.createElement('canvas'); c.width = 320; c.height = 200; const x = c.getContext('2d'), s = Math.max(320 / cv.width, 200 / cv.height); x.drawImage(cv, (320 - cv.width * s) / 2, (200 - cv.height * s) / 2, cv.width * s, cv.height * s); return c.toDataURL('image/jpeg', .8); };
// ortak secenekten gelen, bu cihazda olmayan esyalar
async function urunAl(l) { for (const r of l || []) if (r?.id && Array.isArray(r.olcu) && !S.kat.urun.some(u => u.id === r.id)) { try { await vtIs('put', r); } catch (e) { console.warn(e); } S.kat.urun.push(kendiUrun(r)); } }
const secKart = (ad, r, ac, sil) => el('div', { className: 'kartk' }, el('button', { className: 'kart', onclick: ac }, el('i', { style: r ? `aspect-ratio:8/5;background-image:url(${r})` : 'aspect-ratio:8/5;background:#ffffff14' }), el('span', { textContent: ad })), sil ? el('button', { className: 'silk', textContent: '×', title: 'Sil', ariaLabel: `${ad}: sil`, onclick: sil }) : '');
const secIzg = (...k) => el('div', { className: 'izg', style: 'grid-template-columns:1fr 1fr' }, ...k), secEsya = d => S.kat.urun.filter(u => u.yerel && (d.esya || []).some(e => e.id === u.id)).map(u => u.yerel);
function secenekler(uyari, hazir) {
  sec(null); const l = depo(), i = el('input', { type: 'text', placeholder: 'Örnek: beyaz mutfak', maxLength: 60 }), ac = d => { gecmisEkle(); return durumKur(d); }, ilk = [YEN() && secKart('Yenilenmiş hali', '', () => ac(yeniHal())), secKart('Tadilatsız hali', '', () => ac({}))].filter(Boolean), burada = () => !$('#panel').hidden && $('#panel h2').textContent === 'Seçenekler';
  const yerel = () => l.map(s => secKart(s.ad, s.r, () => ac(s.d), () => { if (!confirm(`“${s.ad}” silinsin mi?`)) return; l.splice(l.indexOf(s), 1); depoY(l); secenekler(); }));
  if (!ORT) return panel('Seçenekler', [el('p', { textContent: 'Kurduğun düzeni kaydet, sonra aynı noktada durup aralarında geçiş yaparak karşılaştır.' }), el('div', { className: 'sat' }, i, el('button', { textContent: 'Kaydet', onclick: () => { l.push({ ad: i.value.trim() || `${l.length + 1}. seçenek`, d: topla(), r: kucuk() }); depoY(l); secenekler(); } })), el('h3', { textContent: 'Kayıtlı' }), secIzg(...ilk, ...yerel())]);
  const yer = el('div', {}, secIzg(...ilk), el('p', { className: 'bekle', textContent: 'Kayıtlar geliyor…' })), not = el('p', { className: 'uyari', textContent: uyari || '' }), hata = e => { not.textContent = e.message; };
  const ciz = o => yer.replaceChildren(secIzg(...ilk, ...o.map(s => secKart(s.ad, s.r, async e => { const b = e.currentTarget; if (b.disabled) return; b.disabled = true; not.textContent = ''; try { const q = await ORT.ac(s.id); await urunAl(q.urunler); await DOS.al(q.d?.dokuDes); await ac(q.d || {}); } catch (x) { hata(x); } b.disabled = false; }, async e => { if (!confirm(`“${s.ad}” silinsin mi? Herkesten silinir.`)) return; e.target.disabled = true; try { ciz(await ORT.sil(s.id)); } catch (x) { hata(x); e.target.disabled = false; } }))));
  const koy = async (ad, d, r, b) => { const y = b.textContent; b.disabled = true; b.textContent = 'Kaydediliyor…'; not.textContent = ''; try { return await ORT.kaydet(ad, r, { ...d, dokuDes: DOS.kullanilan(d) }, secEsya(d)); } finally { b.disabled = false; b.textContent = y; } };
  panel('Seçenekler', [el('p', { textContent: 'Kurduğun düzeni kaydet. Kaydettiklerin bu linki açan herkeste görünür, başkasınınkini açmak kendi düzenini silmez: “Geri al” seninkini getirir.' }),
    el('div', { className: 'sat' }, i, el('button', { textContent: 'Kaydet', onclick: async e => { const s = { ad: i.value.trim() || 'Seçenek ' + new Date().toLocaleString('tr', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }), d: topla(), r: kucuk() }; try { const o = await koy(s.ad, s.d, s.r, e.currentTarget); i.value = ''; ciz(o); } catch (x) { l.push(s); depoY(l); if (burada()) secenekler(x.message + ' Şimdilik bu cihaza kaydettim.'); } } })), not,
    el('h3', { textContent: 'Ortak kayıtlar' }), yer,
    ...(l.length ? [el('h3', { textContent: 'Sadece bu cihazda' }), secIzg(...yerel()), ...l.map(s => el('div', { className: 'sat' }, el('button', { textContent: `Ortak yap: ${s.ad}`, onclick: async e => { try { const o = await koy(s.ad, s.d, s.r, e.currentTarget), j = l.indexOf(s); if (j >= 0) l.splice(j, 1); depoY(l); if (burada()) secenekler('', o); } catch (x) { hata(x); } } })))] : [])]);
  if (hazir) ciz(hazir); else ORT.liste().then(ciz, e => { yer.replaceChildren(secIzg(...ilk)); if (!uyari) hata(e); });
}
$('#secenek').onclick = () => secenekler();
$('#gun').onclick = () => isikDegis(S.isik === 'gece' ? 'gunduz' : 'gece'); $('#ustten').onclick = usttenAc;
$('#foto').onclick = () => { const h = halka.visible; halka.visible = false; ciz(); const a = el('a', { download: `evimiz-${Date.now()}.png`, href: cv.toDataURL('image/png') }); a.click(); halka.visible = h; };
basla().catch(e => { console.error(e); $('#yukle p').textContent = 'Yüklenemedi: ' + e.message; });
