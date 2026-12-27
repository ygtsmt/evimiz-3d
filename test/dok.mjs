import { chromium } from 'playwright-core';
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
const c = await b.newContext({ viewport: { width: 390, height: 800 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 }), p = await c.newPage(); p.on('pageerror', e => console.log('HATA', e.message));
await p.goto('http://localhost:8123/'); await p.waitForFunction(() => document.body.dataset.hazir, null, { timeout: 60000 }); await p.waitForTimeout(1300);
for (const [o, x, y] of [['salon', 200, 640], ['salon', 100, 560], ['oda2', 250, 600]]) {
  await p.evaluate(o => EV.git(o), o); await p.waitForTimeout(500); await p.touchscreen.tap(x, y); await p.waitForTimeout(700);
  const r = () => p.evaluate(() => [document.querySelector('#panel').hidden ? 'kapali' : document.querySelector('#panel h2').textContent, JSON.stringify(Object.values(EV.S.durum.yuzey).map(v => v.ad))]); console.log(o, await r());
  await p.touchscreen.tap(90, 600); await p.waitForTimeout(500); console.log('  panelden secim', await r()); await p.evaluate(() => { const g = document.querySelector('#geri'); for (let i = 0; i < 5 && !g.disabled; i++) g.click(); document.querySelector('#panel .kapat').click(); }); await p.waitForTimeout(600);
}
process.exit();
