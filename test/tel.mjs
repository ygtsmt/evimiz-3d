import { chromium } from 'playwright-core';
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
const ac = async o => { const c = await b.newContext(o), p = await c.newPage(); p.on('pageerror', e => console.log('HATA', e.message)); p.on('console', m => m.type() === 'error' && console.log('KONSOL', m.text().slice(0, 200))); await p.goto('http://localhost:8123/'); await p.waitForFunction(() => document.body.dataset.hazir, null, { timeout: 60000 }); await p.waitForTimeout(1300); return p; };
let p = await ac({ viewport: { width: 390, height: 800 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 });
await p.evaluate(async () => { EV.git('salon'); await new Promise(r => setTimeout(r, 300)); await EV.ekle(EV.S.kat.urun.find(u => u.id === 'koltuk3')); }); await p.waitForTimeout(900); await p.screenshot({ path: 'cikti/tel1.png' });
await p.evaluate(() => { EV.sec(null); document.querySelector('#panel .kapat').click(); }); await p.waitForTimeout(400); await p.touchscreen.tap(200, 640); await p.waitForTimeout(900); await p.screenshot({ path: 'cikti/tel2.png' }); await p.context().close();
p = await ac({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
const yer = () => p.evaluate(() => EV.esyaG.children.map(k => k.userData.id + ' ' + [k.position.x, -k.position.z, k.rotation.y].map(v => v.toFixed(2))).join(' | '));
await p.evaluate(async () => { EV.git('oda1'); await new Promise(r => setTimeout(r, 300)); await EV.ekle(EV.S.kat.urun.find(u => u.id === 'surgulu240')); }); await p.waitForTimeout(500); console.log('once ', await yer());
for (let i = 0; i < 2; i++) { await p.reload(); await p.waitForFunction(() => document.body.dataset.hazir, null, { timeout: 60000 }); await p.waitForTimeout(1200); console.log('sonra', await yer()); }
const hiz = async (o, g) => { await p.evaluate(([o, g]) => { if (g) EV.S.ev.odalar[o].g = g; EV.git(o); }, [o, g]); await p.waitForTimeout(600); return p.evaluate(() => new Promise(r => { let n = 0, t0 = performance.now(); const f = () => { n++; performance.now() - t0 > 2000 ? r(Math.round(n / 2)) : requestAnimationFrame(f); }; requestAnimationFrame(f); })); };
console.log('kare/sn salon', await hiz('salon'), 'banyo aynali', await hiz('banyo', [1.2, 8.7, 128, -.1]), 'oda1 gardirop', await hiz('oda1'));
await p.evaluate(() => EV.esyaKoy('sarkit', 3.8, 5.6, 0, {}, 1)); await p.evaluate(() => EV.isikDegis('gece')); await p.waitForTimeout(1500); console.log('gece lambali', await hiz('salon')); await p.screenshot({ path: 'cikti/tel3.png' });
process.exit();
