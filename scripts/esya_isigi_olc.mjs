import { chromium } from 'playwright-core';
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 900, height: 600 } }); p.on('pageerror', e => console.log('HATA', e.message)); p.on('console', m => m.type() === 'error' && console.log('K', m.text().slice(0, 300)));
await p.goto('http://localhost:8123/'); await p.waitForFunction(() => document.body.dataset.hazir, null, { timeout: 60000 });
for (const mod of await p.evaluate(() => Object.keys(EV.S.ev.isik))) {   // pisirilmis isik modlari (bugun yalniz gunduz)
 console.log(mod, JSON.stringify(await p.evaluate(async mod => {
  const T = await import('three'), { S, R, sahne, esyaG } = EV; if (S.isik !== mod) await EV.isikDegis(mod); await new Promise(r => setTimeout(r, 1500)); const N = 64, rt = new T.WebGLCubeRenderTarget(N, { type: T.FloatType }), cc = new T.CubeCamera(.05, 40, rt), o = {}, tm = R.toneMapping; R.toneMapping = T.NoToneMapping; esyaG.visible = false;
  const oku = () => { const l = [], a = new Float32Array(N * N * 4); for (let f = 0; f < 6; f++) { R.readRenderTargetPixels(rt, 0, 0, N, N, a, f); for (let i = 0; i < N * N; i++) l.push([.2126 * a[i * 4] + .7152 * a[i * 4 + 1] + .0722 * a[i * 4 + 2], f]); } return l; }, orta = l => l.reduce((a, b) => a + b, 0) / l.length;
  for (const [id, z] of Object.entries(S.ev.odalar)) {
    cc.position.set(z.m[0], 1.35, -z.m[1]); cc.update(R, sahne); const A = oku(), E = S.yuzey.map(y => y.material); S.yuzey.forEach((y, i) => { const m = E[i]; y.material = new T.MeshBasicMaterial(m.lightMap ? { color: '#fff', lightMap: m.lightMap, lightMapIntensity: m.lightMapIntensity } : { color: '#000' }); }); const bg = sahne.background; sahne.background = new T.Color(0); cc.update(R, sahne); const B = oku(); sahne.background = bg; S.yuzey.forEach((y, i) => { y.material.dispose(); y.material = E[i]; });
    const duvar = B.filter(([v, f]) => v > 0 && f !== 2).map(q => q[0]), srt = [...duvar].sort((a, b) => a - b), ort = orta(A.map(q => q[0])); o[id] = { prob: +ort.toFixed(4), yuzey: +orta(duvar).toFixed(4), medyan: +srt[srt.length >> 1].toFixed(4), k: +(orta(duvar) / ort).toFixed(2), kmed: +(srt[srt.length >> 1] / ort).toFixed(2) }; }
  R.toneMapping = tm; esyaG.visible = true; return o;
}, mod)).replace(/\},/g, '},\n')); }
await b.close();
