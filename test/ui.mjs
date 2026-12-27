import { chromium } from 'playwright-core';
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1200, height: 750 } }); p.on('pageerror', e => console.log('HATA', e.message));
const ac = async () => { await p.goto('http://localhost:8123/'); await p.waitForFunction(() => document.body.dataset.hazir, null, { timeout: 60000 }); await p.waitForTimeout(700); };
const ev = x => p.evaluate(x); let n = 0; const kare = () => p.screenshot({ path: `cikti/u${n++}.png` });
await ac(); await p.click('text=Salon'); const k0 = await ev('EV.kam.position.toArray()'); await p.keyboard.down('w'); await p.waitForTimeout(900); await p.keyboard.up('w'); const k1 = await ev('EV.kam.position.toArray()'); console.log('yurume m', Math.hypot(k1[0] - k0[0], k1[2] - k0[2]).toFixed(2));
// duvara dogru uzun yuru: disari cikmamali
await p.keyboard.down('Shift'); await p.keyboard.down('w'); await p.waitForTimeout(2500); await p.keyboard.up('w'); await p.keyboard.up('Shift'); console.log('duvarda', await ev('[EV.kam.position.x,-EV.kam.position.z].map(v=>v.toFixed(2))'));
await p.click('text=Salon'); await p.mouse.move(600, 600); await p.mouse.down(); await p.mouse.move(500, 600, { steps: 5 }); await p.mouse.up();
await p.click('text=Salon'); await p.waitForTimeout(300); await p.mouse.click(300, 560); await p.waitForTimeout(500); await kare(); console.log('panel', await ev("document.querySelector('#panel h2').textContent"));
await p.click('#panel .kart:nth-of-type(5)'); await p.waitForTimeout(700); console.log('yuzey', await ev("JSON.stringify(EV.topla().yuzey).slice(0,160)")); await kare();
await p.click('#geri'); await p.waitForTimeout(500); console.log('geri', await ev("JSON.stringify(EV.topla().yuzey)"));
await p.click('#esya'); await p.click('text=Oturma'); await p.click('#panel .izg .kart >> nth=0'); await p.waitForTimeout(1500); await p.click('#panel button:has-text("×"), #panel .x, #panel header button').catch(() => { }); const e0 = await ev('EV.esyaG.children[0].position.toArray()'); await kare();
const px = await ev("(()=>{const v=EV.esyaG.children[0].position.clone();v.y=.4;v.project(EV.kam);return [(v.x+1)*600,(1-v.y)*375]})()"); await p.mouse.move(...px); await p.mouse.down(); await p.mouse.move(px[0] - 250, px[1] - 60, { steps: 12 }); await p.mouse.up(); await p.waitForTimeout(400); console.log('surukle', e0.map(v => v.toFixed(2)), await ev('EV.esyaG.children[0].position.toArray().map(v=>v.toFixed(2))')); await kare();
await p.click('#secenek'); await p.fill('#panel input[type=text]', 'Deneme 1'); await p.waitForTimeout(200); await p.click('#panel button:has-text("Kaydet")'); await p.waitForTimeout(500); await kare();
await ac(); console.log('acilista esya', await ev('EV.esyaG.children.length'), 'secenek', await ev("(JSON.parse(localStorage['ev3d-secenek']||'[]')).map(q=>q.ad)")); setTimeout(() => process.exit(), 3000); await b.close(); process.exit();
