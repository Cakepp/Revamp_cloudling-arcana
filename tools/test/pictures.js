// node tools/test/pictures.js : stills for the docs (docs/img/phase1-*.png)
const {chromium} = require('playwright'), path = require('path'), R = p => path.join(__dirname, '../..', p);
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1120, height: 660}}); await p.goto('file://' + R('preview/test-game.html')); await p.waitForSelector('.go');
  await p.evaluate(async () => { const d = RULES.create({name: 'เค้ก', look: {hat: 1}}); d.lv = 9; d.pts = 45; RULES.autoStat(d); await enter(d); P.x = 280; P.y = 566; }); await p.waitForTimeout(900); await p.screenshot({path: R('docs/img/phase1-village.png')});
  await p.evaluate(() => { P.x = 1390; P.y = 330; G.cam = null; }); await p.waitForTimeout(1500); await p.screenshot({path: R('docs/img/phase1-forest.png')});
  await p.evaluate(async () => { await PQ.enter(); PQ.next(2); G.crystal = null; PQ.next(3); }); await p.waitForTimeout(4300); await p.screenshot({path: R('docs/img/phase1-boss.png')});
  const url = await p.evaluate(async () => {
    const L = []; for (const [k, js] of [['hair', 'novice'], ['hat', 'novice'], ['back', 'novice'], ['body', 'novice']]) LOOKS[k].forEach((_, i) => L.push([js, {hat: 1, hairC: k === 'hair' ? i : 0, [k]: i}])); for (const j of DATA.JOB.novice.next) L.push([j, {hair: L.length % 10}]); for (let i = 0; i < 14; i++) { const q = {}; for (const k in LOOK0) q[k] = Math.floor(rnd() * LOOKS[k].length); L.push([['novice', ...DATA.JOB.novice.next][i % 7], q]); }
    const n = 15, c = document.createElement('canvas'); c.width = n * 60 * 2; c.height = Math.ceil(L.length / n) * 62 * 2; const q = c.getContext('2d'); q.imageSmoothingEnabled = false; q.fillStyle = '#86b05c'; q.fillRect(0, 0, 9999, 9999);
    for (let i = 0; i < L.length; i++) q.drawImage(await dress(L[i][0], fixLook(L[i][1]), 640, 0, 64, 62), i % n * 120 - 4, Math.floor(i / n) * 124, 128, 124); return c.toDataURL();
  }); require('fs').writeFileSync(R('docs/img/phase1-wardrobe.png'), Buffer.from(url.split(',')[1], 'base64')); await b.close();
})();
