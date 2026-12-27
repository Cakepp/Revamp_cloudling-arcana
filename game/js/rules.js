// Combat rules, same formulas as the old game (see docs/02-test-build.md). Pure functions: no drawing, no page.
const RULES = (D => {
  const HPL = {sword: 14, aco: 10, rogue: 9, ranger: 8, mage: 7}, STATS = ['str', 'agi', 'vit', 'int', 'dex', 'luk'];
  const AUTO = {novice: {str: 2, vit: 1, agi: 1}, swordman: {str: 5, vit: 3, dex: 1, agi: 1}, magician: {int: 6, dex: 2, vit: 2}, ranger: {dex: 6, agi: 2, vit: 1, luk: 1},
    rogue: {agi: 5, luk: 3, dex: 1, vit: 1}, acolyte: {int: 5, vit: 3, dex: 1, agi: 1}, summoner: {int: 6, dex: 2, vit: 2}};
  const SUM_MAX = 6, SUM_JOB = 1.35, HOLY_ACO = 1.9 / 1.6;
  const need = lv => D.EXP[lv - 1], statCost = v => 1 + Math.floor((v - 1) / 10), lvMul = l => 1 + .18 * Math.min(l - 1, 4) + .04 * Math.max(0, l - 5);
  const skMax = k => k === 'bash' ? 5 : 10;
  function create(o) {
    const P = {name: o.name, look: o.look, job: 'novice', lv: 1, exp: 0, pts: 5, spt: 1, st: {str: 3, agi: 3, vit: 3, int: 3, dex: 3, luk: 3}, skl: {bash: 1}, gold: 60, pots: 8, stk: 0, buffs: []};
    if (o.job && o.job !== 'novice') { P.lv = D.JOBLV; P.pts += 5 * (P.lv - 1); P.spt += P.lv - 1; setJob(P, o.job); }
    return P;
  }
  function setJob(P, j) { P.job = j; for (const s of D.JOB[j].sk) P.skl[s] = P.skl[s] || 1; }
  const canJob = P => P.job === 'novice' && P.lv >= D.JOBLV;
  function derive(P) {
    const J = D.JOB[P.job], s = {...P.st}, L = P.lv, b = {};
    for (const k in J.st || {}) s[k] += J.st[k];                       // every class carries free stat points
    for (const f of P.buffs) for (const k in f.b) b[k] = (b[k] || 0) + f.b[k];
    const base = J.line === 'rogue' ? s.agi * 1.3 + s.luk * .5 + s.dex * .4 : J.wt === 'bow' ? s.dex * 2 + s.str * .4 : s.str * 2 + s.dex * .4;
    return {
      atk: Math.round((base + L * 1.2) * (1 + (b.atk || 0))), matk: Math.round((s.int * 2.5 + s.dex * .1 + L * 1.5) * (1 + (b.matk || 0))),
      mhp: Math.round(60 * J.hp + s.vit * 11 + L * (HPL[J.line] || 9)), msp: Math.round(20 * J.sp + s.int * 5 + L * 2 + (J.line === 'mage' || J.line === 'aco' ? 0 : L)),
      def: Math.round(s.vit * .6 + (b.def || 0)), delay: Math.max(.3, J.delay - s.agi * .006) / (1 + (b.aspd || 0)), crit: Math.min(.6, .03 + s.luk * .003 + s.agi * .001 + (b.crit || 0)),
      critD: 1.5 + s.luk * .002, dodge: Math.min(.4, s.agi * .0025 + s.luk * .001 + (b.dodge || 0)), spd: Math.min(5, 3.8 + s.agi * .01), range: J.range};
  }
  const DR = (def, lv) => Math.min(.75, def / (def + 5 * lv + 50));
  const elMul = (a, d) => !a || a === 'neutral' ? 1 : D.BEAT[a] === d ? 1.5 : D.BEAT[d] === a ? .75 : (a === 'holy' && d === 'dark') || (a === 'dark' && d === 'holy') ? 1.75 : a === d ? .5 : 1;
  // o = {magic, el, sk, sum}. rnd() in [0,1). -> {x: damage, crit}
  function playerHit(P, S, mob, mul, o, rnd) {
    const J = D.JOB[P.job], basicMagic = !o.sk && (J.magic || J.line === 'aco'), magic = o.magic || basicMagic;
    let x = (magic ? S.matk : S.atk) * mul * (.9 + rnd() * .2) * elMul(o.el, mob.el);
    if (o.sk === 'c_holy' && P.job === 'acolyte') x *= HOLY_ACO;
    if (o.sum) x *= SUM_JOB;
    if (!magic) { x *= D.SZ[J.wt][mob.sz]; if (J.range < 2) x *= 1.2; }
    if (mob.lv > P.lv) x *= Math.max(.5, 1 - .03 * (mob.lv - P.lv));
    const crit = !magic && rnd() < S.crit; if (crit) x *= S.critD;
    return {x: Math.max(1, Math.round(x * (1 - DR(mob.def, P.lv)))), crit};
  }
  function mobHit(P, S, mob, atk, mult, rnd) {
    let x = atk * mult * (.9 + rnd() * .2); if (mob.lv > P.lv) x *= 1 + .04 * (mob.lv - P.lv);
    x *= 1 - DR(S.def, mob.lv); if (D.JOB[P.job].line === 'sword') x *= .85;
    return Math.max(1, Math.round(x));
  }
  const streak = P => P.lv < 3 ? 1 : 1 + Math.min(P.auto ? 10 : 20, Math.floor((P.stk || 0) / 10)) / 100;
  function killExp(P, mob, exp, combo) {
    const g = mob.lv > P.lv ? Math.min(1.25, 1 + .05 * (mob.lv - P.lv)) : P.lv - mob.lv > 5 ? Math.max(.1, 1 - .1 * (P.lv - mob.lv - 5)) : 1;
    return Math.round(exp * g * (1 + Math.min(.5, combo / 200)) * streak(P));
  }
  function gain(P, x) { let up = 0; P.exp += x; while (need(P.lv) && P.exp >= need(P.lv)) { P.exp -= need(P.lv); P.lv++; P.pts += 5; P.spt++; up++; } return up; }
  function autoStat(P) {
    const w = AUTO[P.job];
    for (let g = 0; g < 999; g++) {
      let k = null, b = 1e9; for (const s in w) if (P.pts >= statCost(P.st[s]) && P.st[s] / w[s] < b) { b = P.st[s] / w[s]; k = s; }
      if (!k) break; P.pts -= statCost(P.st[k]); P.st[k]++;
    }
  }
  function autoSkill(P) { const L = D.JOB[P.job].sk; while (P.spt > 0) { const s = L.slice().sort((a, b) => (P.skl[a] || 0) - (P.skl[b] || 0))[0]; if ((P.skl[s] || 0) >= skMax(s)) break; P.skl[s] = (P.skl[s] || 0) + 1; P.spt--; } }
  return {STATS, SUM_MAX, need, statCost, lvMul, skMax, create, setJob, canJob, derive, DR, elMul, playerHit, mobHit, streak, killExp, gain, autoStat, autoSkill};
})(typeof DATA !== 'undefined' ? DATA : require('./data.js'));
if (typeof module !== 'undefined') module.exports = RULES;
