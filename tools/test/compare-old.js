// node tools/test/compare-old.js <old build with window.__E eval hook>  : same hero + same roll must give the same numbers in both games.
const {chromium} = require('playwright'), R = require('../../game/js/rules.js'), D = require('../../game/js/data.js');
(async () => {
  const b = await chromium.launch(), p = await b.newPage(); await p.addInitScript(() => { const r = Math.random; Math.random = () => window.__r === undefined ? r() : window.__r; }); await p.goto('file://' + process.argv[2]); await p.waitForTimeout(2500);
  let bad = 0, n = 0; const eqs = (k, a, c) => { n++; if (Math.abs(a - c) > 1e-6) { bad++; console.log('DIFF', k, 'old', a, 'new', c); } };
  for (const job of Object.keys(D.JOB)) for (const lv of [1, 10, 12]) {
    if (job !== 'novice' && lv < 10) continue;
    const P = R.create({name: 'x'}); P.lv = lv; P.pts = 5 * lv; if (job !== 'novice') R.setJob(P, job); R.autoStat(P); const S = R.derive(P);
    const old = await p.evaluate(([job, lv, st, skl]) => __E(`(()=>{ initP(newChar('x')); const a=${JSON.stringify({job, lv, st, skl})};
      P.job=a.job;P.lv=a.lv;P.st={...P.st,...a.st};P.skl=a.skl;P.buffs=[];derive();
      const o={atk:P.atk,matk:P.matk,mhp:P.mhp,msp:P.msp,def:P.def,delay:P.delay,crit:P.crit,critD:P.critD,dodge:P.dodge,spd:P.spd,range:P.range,need:need(P.lv),hit:{},mob:{}};
      window.__r=.75;
      for(const t of ['jelly','pjelly','mush','bmush','mushking']){ const T=(m,op)=>{const q=mkMon(t,P.x+1,P.y);q.hp=q.mhp=1e6;pDmg(q,m,op);return 1e6-q.hp};
        o.hit[t]=[T(1,{basic:1})]; for(const s of JOB[a.job].sk){const d=skData(s);if(d.m&&d.k!=='summon')o.hit[t].push(T(d.mul,{magic:d.magic,el:d.el,sk:s}))}
        P.hp=P.mhp;const q=mkMon(t,P.x+1,P.y);mhit(q,1);o.mob[t]=Math.round(P.mhp-P.hp);}
      window.__r=undefined;return JSON.stringify(o)})()`), [job, lv, P.st, P.skl]).then(JSON.parse);
    const eq = (k, a, c) => { n++; if (Math.abs(a - c) > 1e-6) { bad++; console.log('DIFF', job, lv, k, 'old', a, 'new', c); } };
    for (const k of ['atk', 'matk', 'mhp', 'msp', 'def', 'delay', 'crit', 'critD', 'dodge', 'spd', 'range']) eq(k, old[k], S[k]);
    eq('need', old.need, R.need(lv)); const rnd = () => .75;
    for (const t in D.MOB) {
      const h = [R.playerHit(P, S, D.MOB[t], 1, {}, rnd).x];
      for (const s of D.JOB[job].sk) { const d = D.SK[s]; if (d.m && d.k !== 'summon') h.push(R.playerHit(P, S, D.MOB[t], d.m * R.lvMul(P.skl[s]), {magic: d.magic, el: d.el, sk: s}, rnd).x); }
      h.forEach((x, i) => eq('hit ' + t + i, old.hit[t][i], x)); eq('mob ' + t, old.mob[t], R.mobHit(P, S, D.MOB[t], D.MOB[t].atk, 1, rnd));
    }
  }
  // gear: base numbers, and what they do to the hero
  for (const lv of [1, 7, 8, 14]) eqs('tier', ...(await p.evaluate(lv => __E('gTier(' + lv + ')'), lv).then(v => [v, R.gTier(lv)])));
  for (const t of [0, 1]) for (const [k, x] of [...Object.keys(D.GEAR.WB).map(w => ['weapon', w]), ...['hat', 'top', 'bot'].flatMap(k => Object.keys(D.GEAR.ACLS).map(c => [k, c]))]) {
    const it = R.gear(k, t, x), o = await p.evaluate(([k, t, x]) => __E(`(()=>{initP(newChar('x'));P.eq={};P.buffs=[];P.lv=10;derive();const K=()=>[P.atk,P.matk,P.mhp,P.def,P.crit],a=K();let b;if('${k}'==='weapon'){b={};for(const s in WB['${x}'])b[s]=s==='crit'?WB['${x}'][s]:Math.round(WB['${x}'][s]*TMUL[${t}]);P.eq.weapon={id:1,k:'weapon',tier:${t},rar:0,ref:0,opts:[],cards:[],slots:0,wt:'${x}',base:b,n:'x'}}else{P.eq['${k}']=clsApply(mkArm('${k}',${t},0),'${x}')}derive();return JSON.stringify(K().map((v,i)=>v-a[i]))})()`), [k, t, x]).then(JSON.parse);
    const P = R.create({name: 'x'}); P.lv = 10; const f = () => { const s = R.derive(P); return [s.atk, s.matk, s.mhp, s.def, s.crit]; }, a = f(); P.eq[k] = it; f().forEach((v, i) => eqs(['atk', 'matk', 'hp', 'def', 'crit'][i] + ' of ' + it.n, o[i], v - a[i]));
  }
  console.log(bad ? bad + ' of ' + n + ' differ' : 'OK: ' + n + ' numbers match the old game'); await b.close();
})();
