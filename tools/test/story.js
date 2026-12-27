// node tools/test/story.js : plays the whole phase-one story on auto (all quests, gear, party quest, job change), then loads an old save.
const {chromium, devices} = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(), p = await (await b.newContext({...devices['iPhone 14']})).newPage(), er = []; p.on('pageerror', e => er.push(e.message));
  await p.goto('file://' + path.join(__dirname, '../../preview/test-game.html')); await p.waitForSelector('.go');
  const r = await p.evaluate(async () => {
    const d = RULES.create({name: 'ทดสอบ', look: {}}); d.autoPt = true; await enter(d); G.on = false; QUEST.claim(); const log = []; let t = 0, dead = 0, was = false, last = P.qi;
    const step = () => { if (!P.dead) P.auto = true; tick(1 / 30, {x: 0, y: 0, k: 1}); t += 1 / 30; if (P.dead && !was) dead++; was = P.dead; };
    while (QUEST.cur() && t < 3000) {
      const q = QUEST.cur(); if (QUEST.done(q)) { QUEST.claim(); log.push(q.n + ' ' + Math.round(t) + 's Lv' + P.lv); continue; }
      if (q.boss && P.lv >= 8 && MAP.id === 'field' && !P.dead) { await PQ.enter(); G.on = false; } if (q.job && RULES.canJob(P) && MAP.id === 'field') { await changeJob('magician'); continue; }
      if (q.t && !P.dead) P.tg = P.tg && !P.tg.dead ? P.tg : nearest(200, m => m.t === q.t && !m.leader); if (q.lead && !P.dead) P.tg = P.tg && !P.tg.dead && P.tg.leader ? P.tg : nearest(200, m => m.leader && m.d.lv < 4); step();
    }
    const o = {log, dead, lv: P.lv, job: P.job, gold: P.gold, eq: RULES.SLOT.map(k => P.eq[k] && P.eq[k].n), pot: P.pots};
    localStorage.setItem(SAVE_KEY, JSON.stringify({name: 'เก่า', look: {hair: 1, hairC: 2, skinC: 0, scarfC: 0, body: 1}, job: 'ranger', lv: 11, exp: 5, pts: 0, spt: 0, st: d.st, skl: {a_double: 1, a_rain: 1, a_leap: 1}, gold: 9, pots: 1, kills: 3}));
    await enter(readSave()); o.old = [P.lv, P.look.hat, P.bag.length, P.qi]; return o;
  }); console.log(JSON.stringify(r, null, 1), er.length ? er : 'no errors'); await b.close();
})();
