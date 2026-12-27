// node tools/test/play.js [job] : lets the auto-player run 6 game minutes per class at high speed and reports how it went.
const {chromium, devices} = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch(), file = 'file://' + path.join(__dirname, '../../preview/test-game.html');
  await Promise.all((process.argv[2] ? [process.argv[2]] : ['novice', 'swordman', 'magician', 'ranger', 'rogue', 'acolyte', 'summoner']).map(async job => {
    const p = await (await b.newContext({...devices['iPhone 14']})).newPage(), er = []; p.on('pageerror', e => er.push(e.message)); await p.goto(file); await p.waitForSelector('.go');
    const r = await p.evaluate(async job => {
      const d = RULES.create({name: 'ทดสอบ', look: {hair: 1, hairC: 2, body: 1, back: 2, face: 3}, job}); d.autoPt = true; RULES.autoStat(d); RULES.autoSkill(d); await enter(d); G.on = false;
      const used = {}, uc = cast; cast = function (k, ...a) { used[k] = (used[k] || 0) + 1; return uc(k, ...a); }; let deaths = 0, was = false, stuck = 0, min = 1, lvAt = {}, bad = 0;
      for (let i = 0; i < 360 * 30; i++) { if (!P.dead) P.auto = true; const k0 = P.kills; tick(1 / 30, {x: 0, y: 0, k: 1}); if (P.dead && !was) deaths++; was = P.dead; min = Math.min(min, P.hp / S.mhp); stuck = P.kills > k0 ? 0 : stuck + 1; bad = Math.max(bad, stuck); if (!lvAt[P.lv]) lvAt[P.lv] = Math.round(i / 30); if (![P.x, P.y, P.hp, P.sp].every(Number.isFinite)) throw new Error('NaN'); }
      // then the party quest, three tries, still on auto
      const pq = []; for (let q = 0; q < 3; q++) { if (P.lv < PQ.LV) { P.lv = PQ.LV; P.pts += 35; RULES.autoStat(P); derive(); } while (P.dead) tick(1 / 30, {x: 0, y: 0, k: 1}); await PQ.enter(); G.on = false; let i = 0, best = 1; for (; i < 300 * 30 && MAP.id === 'arena'; i++) { if (!P.dead) P.auto = true; tick(1 / 30, {x: 0, y: 0, k: 1}); best = Math.max(best, PQ.st); } pq.push((best === 4 ? 'win' : 'lost in stage ' + best) + ' ' + Math.round(i / 30) + 's'); }
      const gear = RULES.SLOT.map(k => P.eq[k] && P.eq[k].n), quest = P.qi + ':' + P.qn;
      return {pq, gear, quest, lv: P.lv, kills: P.kills, deaths, gold: P.gold, pots: P.pots, used, longestWithoutKill: Math.round(bad / 30) + 's', lvAt};
    }, job); console.log(job, JSON.stringify(r), er.length ? er : 'no errors');
  })); await b.close();
})();
