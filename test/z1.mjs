import { chromium } from 'playwright-core';
const b = await chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless: true, args: ['--use-angle=metal', '--enable-gpu', '--ignore-gpu-blocklist'] });
const p = await b.newPage({ viewport: { width: 1200, height: 750 } }); p.on('pageerror', e => console.log('HATA', e.message)); p.on('dialog', d => { console.log('DIALOG', d.message()); d.accept(); });
await p.goto('http://localhost:8123/'); await p.waitForFunction(() => document.body.dataset.hazir, null, { timeout: 60000 }); await p.waitForTimeout(500); const ev = x => p.evaluate(x);
const son = "EV.esyaG.children.map(k=>k.userData.id+'@'+EV.odaBul(k.position.x,-k.position.z)+' '+k.position.toArray().map(v=>+v.toFixed(2))).join(' | ')";
// kopya
await ev("(async()=>{EV.git('oda1');await EV.ekle(EV.S.kat.urun.find(u=>u.id=='dolap150'))})()"); for (let i = 0; i < 3; i++) { await p.click('text=Kopyala'); await p.waitForTimeout(500); } console.log('kopya', await ev(son)); await p.screenshot({ path: 'cikti/zz0.png' });
// geri al zinciri
for (let i = 0; i < 4; i++) { await p.click('#geri'); await p.waitForTimeout(400); } console.log('geri al sonrasi', await ev('EV.esyaG.children.length'));
// cift tik
await ev("EV.git('salon')"); await p.click('#esya'); await p.click('text=Oturma'); const c = await p.locator('.kart').first().boundingBox(); await p.mouse.dblclick(c.x + 40, c.y + 40, { delay: 60 }); await p.waitForTimeout(1500); console.log('cift tik', await ev(son), await ev("JSON.stringify(EV.esyaG.children[0].userData.pm)"));
console.log('cerceve', await ev("(()=>{const h=EV.S.kok.parent.children.find(o=>o.type==='Box3Helper');const k=EV.esyaG.children[0];return h?[h.box.min.x,h.box.max.x,k.position.x].map(v=>+v.toFixed(2)):'yok'})()"));
for (const i of ['perde240', 'masa160', 'bitki', 'tv55']) await ev(`(async()=>{EV.git('salon');await EV.ekle(EV.S.kat.urun.find(u=>u.id=='${i}'))})()`); await ev('EV.sec(null)'); await p.waitForTimeout(400); console.log(await ev(son)); await p.screenshot({ path: 'cikti/zz1.png' });
// ustten ekle
await p.click('#ustten'); for (const i of ['lavabo80', 'perde170', 'tablo']) await ev(`EV.ekle(EV.S.kat.urun.find(u=>u.id=='${i}'))`); await p.waitForTimeout(500); await ev('EV.sec(null)'); console.log('ustten', await ev(son)); await p.mouse.move(700, 200); for (let i = 0; i < 6; i++) await p.mouse.wheel(0, -120); await p.waitForTimeout(400); await p.screenshot({ path: 'cikti/zz2.png' }); await p.click('#ustten');
// kapi butun ev + cam tik
console.log('kapi', await ev("(()=>{const o=EV.S.yuzey.find(o=>o.userData.anahtar.startsWith('Kapi_Oda3_Kanat|kapi_mese'));EV.S.durum.yuzey={};return o.userData.anahtar})()"));
await ev("EV.git('oda1')"); await p.evaluate(() => { EV.kam.rotation.set(0, 0, 0); }); await p.mouse.click(520, 330); await p.waitForTimeout(500); console.log('tik panel', await p.textContent('#panel h2')); await p.screenshot({ path: 'cikti/zz3.png' });
setTimeout(() => process.exit(), 2500); await b.close(); process.exit();
