// The world: hero, monsters, skills, drops, levels, saving. Distances are in tiles of the old game (MAP.dist).
const G = {t: 0, mobs: [], sums: [], allies: [], crystal: null, drops: [], fx: [], shots: [], tele: [], txt: [], later: [], combo: {n: 0, t: 0}, shake: 0, on: false};
let P = null, S = null;                                             // hero and its worked-out stats
const T = MAP.T, dist = MAP.dist, rnd = Math.random, ri = (a, b) => a + Math.floor(rnd() * (b - a + 1)), JOB = () => DATA.JOB[P.job];
const SAVE_KEY = 'cloudling-revamp-test-1', KEEP = ['name', 'look', 'job', 'lv', 'exp', 'pts', 'spt', 'st', 'skl', 'gold', 'pots', 'kills', 'autoPt', 'eq', 'bag', 'hunts', 'offer', 'qi', 'qn'];
const save = () => { if (!P) return; const o = {}; for (const k of KEEP) o[k] = P[k]; try { localStorage.setItem(SAVE_KEY, JSON.stringify(o)); } catch (e) { G.noSave = true; } };
const readSave = () => { try { const o = JSON.parse(localStorage.getItem(SAVE_KEY)); return o && DATA.JOB[o.job] && o.st ? o : null; } catch (e) { return null; } };
const derive = () => { S = RULES.derive(P); P.hp = Math.min(P.hp ?? S.mhp, S.mhp); P.sp = Math.min(P.sp ?? S.msp, S.msp); };
const later = (t, f) => G.later.push({t, f});
const fx = (k, x, y, o) => G.fx.push({k, x, y, t: 0, l: .42, ...o});
const ring = (x, y, r, c, l = .35) => G.fx.push({k: 'ring', x, y, r: r * T, c, t: 0, l});
const say = (o, s, c, big) => { if (G.txt.length < 60) G.txt.push({x: o.x + (rnd() - .5) * 10, y: o.y - (o.h || 34), im: pixText(s, c, big ? 2 : 1), t: 0}); };

async function start(data) {
  MAP.use('field'); PQ.on = false;
  P = {eq: {}, bag: [], hunts: [], offer: null, qi: 0, qn: 0, ...data, look: fixLook(data.look), buffs: [], auto: false, x: MAP.HOME.x, y: MAP.HOME.y, dir: 0, left: false, step: 0, idle: 0, cd: 0, scd: {}, potCd: 0, last: -9, stk: 0, kills: data.kills || 0, h: 44, hp: undefined, sp: undefined};
  S = null; derive(); P.hp = S.mhp; P.sp = S.msp; Object.assign(G, {sums: [], allies: [], crystal: null, drops: [], fx: [], shots: [], tele: [], txt: [], later: [], combo: {n: 0, t: 0}, zone: '', cam: null});
  P.sheet = await heroSheet(P.job, P.look); for (const o of MAP.maps.field.npcs) if (!o.bear && !o.sheet) o.sheet = await heroSheet(o.job, o.look); spawn(); G.on = true; save();
}
async function changeJob(j) { if (!RULES.canJob(P) || !JOB().next.includes(j)) return; RULES.setJob(P, j); const w = P.eq.weapon; if (w && !RULES.canEq(P, w)) { P.bag.push(w); P.eq.weapon = null; UI.toast('อาวุธเดิมใช้กับอาชีพนี้ไม่ได้ เก็บเข้ากระเป๋าแล้ว'); } if (P.autoPt) { RULES.autoStat(P); } const s = await heroSheet(j, P.look); P.sheet = s; derive(); P.hp = S.mhp; P.sp = S.msp; fx('level', P.x, P.y, {l: .7}); fx('holy', P.x, P.y, {l: .6}); SFX('job'); QUEST.job(); save(); }

// ---- monsters
function mkMob(t, x, y, pack, leader) {
  const d = DATA.MOB[t], boss = t === 'mushking', hp = Math.round(d.hp * (leader ? 8 : 1));
  return {t, d, x, y, hx: x, hy: y, pack, leader, hp, mhp: hp, atk: d.atk * (leader ? 2.5 : 1), exp: Math.round(d.exp * (leader ? 6 : 1)), boss, sc: boss ? d.sc : leader ? 1.45 : 1, h: boss ? 92 : leader ? 44 : 32,
    row: Object.keys(DATA.MOB).indexOf(t) + (leader ? 4 : 0), st: 'idle', cd: rnd(), wt: rnd() * 3, wx: x, wy: y, hop: 0, f: 0, ph: rnd() * 8, fl: 0, slow: 0, taunt: 0, ft: 0, foe: null, dead: false, rt: 0, busy: 0, kx: 0, ky: 0, lunge: 0};
}
const near = (p, r) => { for (let i = 0; i < 12; i++) { const a = rnd() * 6.283, d = Math.sqrt(rnd()) * r * T, q = {x: p.x + Math.cos(a) * d, y: p.y + Math.sin(a) * d / 2}, z = {...q}; MAP.push(z, 9); if (Math.abs(z.x - q.x) + Math.abs(z.y - q.y) < 1) return q; } return {x: p.x, y: p.y}; };
function spawn() { G.mobs = []; for (const k of MAP.packs) { for (let i = ri(7, 10); i--;) { const p = near(k, 4); G.mobs.push(mkMob(k.t, p.x, p.y, k.id, false)); } const p = near(k, 1.5); G.mobs.push(mkMob(k.t, p.x, p.y, k.id, true)); } }
const inR = (o, r) => G.mobs.filter(m => !m.dead && dist(m, o) <= r + m.sc * .3);
const nearest = (r, ok = () => true, o = P) => { let b = null, bd = r; for (const m of G.mobs) if (!m.dead && ok(m)) { const d = dist(m, o); if (d < bd) { bd = d; b = m; } } return b; };
function wake(m) {
  if (m.st === 'idle') m.st = 'chase';
  let cap = m.d.lv <= 5 ? 1 : 99; for (const o of G.mobs) if (cap > 0 && !o.dead && o.pack === m.pack && o.st === 'idle' && dist(o, m) < 4.5) { o.st = 'chase'; cap--; }
}
function strike(m, mul, o = {}) {                                   // hero (or a wisp) hits a monster
  if (!m || m.dead) return 0; const {x, crit} = RULES.playerHit(P, S, m.d, mul, o, rnd);
  if (m.boss && m.guard) return 0; SFX(crit ? 'crit' : 'hit'); m.hp -= x; m.fl = .16; P.last = G.t; if (m.st === 'idle') wake(m); say(m, x, crit ? '#ffd76a' : o.sum ? '#a9f5e0' : '#ffffff', crit);
  if (crit) G.shake = Math.max(G.shake, .12); if (o.slow) m.slow = Math.max(m.slow, o.slow); if (m.hp <= 0) kill(m); return x;
}
const aoe = (o, r, mul, op, kind) => { const L = inR(o, r); for (const m of L) { strike(m, mul, op); if (kind) fx(kind, m.x, m.y + 1); } return L.length; };
function kill(m) {
  SFX(m.boss ? 'boss' : 'pop'); m.dead = true; m.hp = 0; m.rt = m.leader ? 30 : 12; m.die = 0; fx('puff', m.x, m.y); P.kills++; if (m.leader) G.shake = .3;
  if (P.tg === m) P.tg = nearest(5, x => x.st === 'chase') || (P.auto || P.keep ? nearest(4) : null);
  if (P.dead) return; G.combo.n++; G.combo.t = 3; P.stk++;
  const e = RULES.killExp(P, m.d, m.exp, G.combo.n), up = RULES.gain(P, e), n = m.leader ? 3 : 1, lv = m.d.lv; G.txt.push({x: P.x, y: P.y - 52, im: pixText('+' + e + ' EXP', '#c9a6ff'), t: 0});
  if (rnd() < .7) for (let i = 0; i < n; i++) drop(m, 'gold', Math.max(1, Math.round(ri(lv, lv * 3) * RULES.streak(P))));
  if (rnd() < (m.leader ? .4 : .05)) drop(m, 'pot', 1);
  if (!m.boss && rnd() < DATA.GEAR.DROP[m.leader ? 'leader' : 'normal']) { const it = RULES.rollGear(P, RULES.gTier(lv), rnd); if (it) drop(m, 'gear', it); }
  if (up) levelUp(); QUEST.kill(m); PQ.kill(m);
}
function levelUp() {
  SFX('level');
  if (P.autoPt) { RULES.autoStat(P); RULES.autoSkill(P); }
  derive(); P.hp = S.mhp; P.sp = S.msp; fx('level', P.x, P.y, {l: .8}); G.txt.push({x: P.x, y: P.y - 62, im: pixText('LEVEL UP!', '#ffd76a', 2), t: -.4}); UI.toast('เลเวลอัป! ตอนนี้ Lv ' + P.lv + (RULES.canJob(P) ? ' เปลี่ยนอาชีพได้แล้ว' : '')); save();
}
const drop = (o, k, v) => G.drops.push({k, v, x: o.x + (rnd() - .5) * 26, y: o.y + (rnd() - .5) * 13, t: 0});

function tickMob(m, dt) {
  if (m.dead) { m.die += dt; m.rt -= dt; if (m.pack < 0) return; if (m.rt <= 0) { const k = MAP.packs[m.pack], p = near(k, 4); Object.assign(m, mkMob(m.t, p.x, p.y, m.pack, m.leader)); fx('puff', m.x, m.y); } return; }
  m.fl -= dt; m.slow -= dt; m.cd -= dt; m.taunt -= dt; m.lunge -= dt; m.ph += dt * 7; m.moving = false;
  if (m.kx || m.ky) { m.x += m.kx * dt * T; m.y += m.ky * dt * T / 2; const q = Math.pow(.02, dt); m.kx *= q; m.ky *= q; if (Math.hypot(m.kx, m.ky) < .3) m.kx = m.ky = 0; }
  const go = (x, y, sp) => {                                        // hopping: the average speed is the old speed, but it only travels while in the air
    const dx = x - m.x, dy = (y - m.y) * 2, d = Math.hypot(dx, dy); if (d < 2) return false; m.hop += dt * (sp > .6 ? 11 : 9); if (m.hop >= 8) m.hop -= 8; m.moving = true;
    const v = sp * T * dt * (m.slow > 0 ? .5 : 1) * (m.hop >= 2 && m.hop < 7 ? 1.6 : 0), k = Math.min(d, v) / d; m.x += dx * k; m.y += dy * k / 2; if (Math.abs(dx) > 3) m.left = dx < 0; return true;
  };
  if (m.st === 'idle') { if (m.hp < m.mhp) m.hp = Math.min(m.mhp, m.hp + m.mhp * dt * .2); m.wt -= dt; if (m.wt <= 0) { m.wt = 2 + rnd() * 3; const p = near({x: m.hx, y: m.hy}, 2); m.wx = p.x; m.wy = p.y; } if (!go(m.wx, m.wy, m.d.spd * .4)) m.hop = 0; return; }
  m.ft -= dt;
  if (m.ft <= 0 || !m.foe || m.foe.gone || m.foe.dead) { m.ft = .5; let b = null, bd = 1e9; for (const f of [P, ...G.sums, ...G.allies, ...(G.crystal ? [G.crystal] : [])]) { if (f.dead || f.gone) continue; let d = dist(f, m); if (d > 16) continue; if (f === P && m.taunt > 0) d -= 50; if (f.crystal) d -= 6; if (d < bd) { bd = d; b = f; } } m.foe = b; }
  const f = m.foe; if (!f || m.pack >= 0 && dist(m, {x: m.hx, y: m.hy}) > 12) { m.st = 'idle'; m.hp = m.mhp; m.foe = null; if (P.tg === m) P.tg = null; return; }
  if (m.busy > 0) { m.busy -= dt; return; }
  if (m.boss) PQ.boss(m, dt); if (m.busy > 0) return;
  if (P.lv >= 3 && !m.boss) {                                                  // marked slam: stand out of the red circle
    m.spc = (m.spc ?? 2 + rnd() * 5) - dt;
    if (m.spc <= 0 && dist(f, m) <= 2.4) {
      if (G.tele.length >= 3) m.spc = .3 + rnd() * .5;
      else { const w = m.leader ? 1 : .8; m.spc = (m.leader ? 6 : f === P && P.auto ? 11 : 7) + rnd() * 2; m.busy = w + .3; m.charge = w; G.tele.push({x: m.x, y: m.y, r: (m.leader ? 2.1 : 1.6) + (m.sc - 1) * .6, t: 0, w, m, mult: m.leader ? 3 : f === P && P.auto ? 2 : 2.5}); return; }
    }
  }
  if (dist(f, m) > m.d.rng + (m.sc - 1) * .4) go(f.x, f.y, m.d.spd);
  else { m.hop = 0; m.left = f.x < m.x; if (m.cd <= 0) { m.cd = m.d.aspd; m.lunge = .36; m.lx = f.x - m.x; m.ly = f.y - m.y; later(.17, () => { if (!m.dead && !f.dead && !f.gone && dist(f, m) < m.d.rng + 1) f === P ? bite(m, 1) : hurtOther(f, m, 1); }); } }
}
function bite(m, mult, sure) {
  if (P.dead) return; if (!sure && rnd() < S.dodge * (m.boss ? .5 : 1)) { say(P, 'MISS', '#a8e8ff'); return; }
  const x = RULES.mobHit(P, S, m.d, m.atk, mult, rnd); P.hp -= x; P.fl = .16; P.last = G.t; SFX('hurt'); say(P, x, '#ff8a80'); if (sure) { P.stk = 0; G.shake = .25; if (!P.act) act('hurt', .25); } if (P.hp <= 0) die();
}
function hurtSum(s, d) { d = Math.max(1, Math.round(d * .5)); s.hp -= d; s.fl = .15; say(s, d, '#ffb0b0'); }
const hurtOther = (f, m, mult) => f.ally ? PQ.hurt(f, m, mult) : f.crystal ? PQ.crack(f, m, mult) : hurtSum(f, m.atk * mult);
function die() {
  SFX('die'); PQ.fail('ฮีโร่ล้ม');
  P.dead = true; P.hp = 0; P.dt = 3; P.dieT = 0; P.tg = P.goal = P.act = null; P.auto = false; P.stk = 0; const lose = Math.floor(RULES.need(P.lv) * .05); P.exp = Math.max(0, P.exp - lose);
  G.sums = []; UI.toast('ล้มแล้ว จะฟื้นที่หมู่บ้านใน 3 วินาที'); save();
}

// ---- gear
const BAG = 30;
function gotGear(it) {
  SFX('item'); if (RULES.better(P, it)) { const old = P.eq[it.k]; P.eq[it.k] = it; if (old) P.bag.push(old); derive(); UI.toast('ใส่ ' + it.n + ' ให้แล้ว ดีกว่าของเดิม'); } else { P.bag.push(it); UI.toast('ได้ ' + it.n); }
  if (P.bag.length > BAG) { const v = P.bag.shift(), g = RULES.sellPrice(v); P.gold += g; UI.toast('กระเป๋าเต็ม ขาย ' + v.n + ' ได้ ' + g + 'G'); } save();
}
function equip(i) { const it = P.bag[i]; if (!it || !RULES.canEq(P, it)) return; P.bag.splice(i, 1); if (P.eq[it.k]) P.bag.push(P.eq[it.k]); P.eq[it.k] = it; SFX('item'); derive(); save(); }
function unequip(k) { if (P.eq[k]) { P.bag.push(P.eq[k]); P.eq[k] = null; derive(); save(); } }
function sell(i) { const it = P.bag.splice(i, 1)[0]; if (it) { P.gold += RULES.sellPrice(it); SFX('coin'); save(); } }
const stage = () => { SFX.song(MAP.id === 'arena' ? 'boss' : MAP.inTown(P) ? 'town' : P.x > 1040 ? 'wood' : 'field'); };

// ---- hero actions
const act = (k, l) => { P.act = {k, t: 0, l}; };
const face = o => { const dx = o.x - P.x, dy = o.y - P.y; if (Math.abs(dx) > 1) P.left = dx < 0; P.dir = dy < -2 ? 1 : 0; };
const skRange = s => s.magic || s.proj ? Math.max(S.range, 5) : Math.max(S.range, 1.6);
const NEED_T = {hit: 1, aoeTarget: 1};
function shoot(t, kind, hit) { const o = {x: P.x + (P.left ? -14 : 14), y: P.y, z: 20, t, kind, hit, sp: kind === 'arrow' ? 14 : 10, l: 0}; G.shots.push(o); }
function basic(t) {
  SFX(JOB().proj ? 'shoot' : 'swing');
  const J = JOB(), l = Math.min(.5, S.delay * .8); face(t); act('atk', l); P.last = G.t;
  if (J.proj) later(l * .5, () => { if (!t.dead) shoot(t, J.proj, () => { strike(t, 1); fx(J.proj === 'arrow' ? 'arrow' : 'hit', t.x, t.y + 1); }); });
  else later(l * .36, () => { if (!t.dead && dist(P, t) < S.range + t.sc * .3 + 1) { strike(t, 1); fx('hit', t.x, t.y + 1, {l: .3}); } });
}
function useSkill(k, quiet) {
  const s = DATA.SK[k], lv = P.skl[k] || 0; if (!s || !lv || P.dead || P.scd[k] > 0) return false;
  if (P.sp < s.sp) { if (!quiet) UI.toast('SP ไม่พอ'); return false; }
  let t = P.tg && !P.tg.dead ? P.tg : null;
  if (NEED_T[s.k]) { t = t || nearest(skRange(s) + 3); if (!t) { if (!quiet) UI.toast('ไม่มีมอนอยู่ใกล้ ๆ'); return false; } P.tg = t; P.keep = true; if (dist(P, t) > skRange(s) + t.sc * .3) { P.q = k; return true; } }
  cast(k, s, t || nearest(8), lv); return true;
}
function cast(k, s, t, lv) {
  P.q = null; P.sp -= s.sp; P.scd[k] = s.cd; P.last = G.t; if (t) face(t); const mul = (s.m || 1) * RULES.lvMul(lv), o = {magic: s.magic, el: s.el, sk: k, slow: s.slow}, J = JOB(), swing = s.k === 'hit' && !s.magic || k === 's_whirl' || k === 'a_rain' || k === 'g_steal';
  SFX(s.k === 'heal' || s.recall ? 'heal' : s.k === 'buff' || s.k === 'taunt' || s.k === 'summon' ? 'buff' : swing ? 'swing' : 'magic'); act(swing ? 'atk' : 'cast', swing ? .4 : .45); const at = .2;
  switch (s.k) {
    case 'hit': for (let i = 0; i < (s.shots || 1); i++) later(at + i * .12, () => {
      if (!t || t.dead) return; const pj = s.proj || J.proj;
      if (pj) shoot(t, pj, () => { strike(t, mul, o); fx(s.el === 'fire' ? 'fire' : 'arrow', t.x, t.y + 1); }); else { strike(t, mul, o); fx('slash', t.x, t.y + 1, {l: .3}); }
    }); break;
    case 'aoeSelf': later(at, () => { ring(P.x, P.y, s.r, s.el === 'water' ? '#8fd0f5' : '#fff2b4'); if (s.el === 'water') for (let i = 0; i < 6; i++) fx('ice', P.x + Math.cos(i * 1.05) * s.r * T * .7, P.y + Math.sin(i * 1.05) * s.r * T * .35, {l: .6}); else G.fx.push({k: 'whirl', x: P.x, y: P.y, r: s.r * T, t: 0, l: .3}); aoe(P, s.r, mul, o, s.el === 'water' ? null : 'hit'); G.shake = .12; }); break;
    case 'aoeTarget': { const c = {x: t.x, y: t.y}, kind = {wind: 'bolt', holy: 'holy'}[s.el] || 'hit'; later(at + (s.rain ? .15 : 0), () => { ring(c.x, c.y, s.r, {wind: '#ffe66a', holy: '#ffe08a'}[s.el] || '#d9f7a8');
      if (s.rain) G.fx.push({k: 'rain', x: c.x, y: c.y, r: s.r * T, t: 0, l: .45, s: [...Array(14)].map(() => [rnd() * 6.283, Math.sqrt(rnd()), rnd() * .5])}); else fx(kind, c.x, c.y + 1, {l: .5});
      aoe(c, s.r, mul, o, s.rain ? 'arrow' : 'hit'); if (kind === 'bolt') G.shake = .18;
      if (s.gold) for (let i = 0; i < s.gold; i++) drop(c, 'gold', Math.max(1, ri(2, 5) * t.d.lv)); }); break; }
    case 'taunt': buff(k, s); ring(P.x, P.y, s.r, '#f0915a', .5); for (const m of inR(P, s.r)) { m.st = 'chase'; m.taunt = s.dur; m.ft = 0; } break;
    case 'buff':
      if (s.recall) { for (const q of G.sums) { q.hp = Math.min(q.mhp, q.hp + q.mhp * s.recall); const p = near(P, 1.2); q.x = p.x; q.y = p.y; fx('heal', q.x, q.y); } break; }
      if (s.sumbind) P.bind = G.t + s.dur; buff(k, s); fx(k === 'g_hide' ? 'puff' : 'level', P.x, P.y, {l: .6}); break;
    case 'heal': { const v = Math.round(S.mhp * s.heal * RULES.lvMul(lv)); heal(v); for (const q of G.sums) if (dist(q, P) < 6) q.hp = Math.min(q.mhp, q.hp + q.mhp * s.heal); fx('heal', P.x, P.y, {l: .7}); for (const q of G.allies) if (!q.dead && dist(q, P) < 6) q.hp = Math.min(q.mhp, q.hp + q.mhp * s.heal); break; }
    case 'leap': { const a = t ? Math.atan2((P.y - t.y) * 2, P.x - t.x) : 0; fx('puff', P.x, P.y); P.jump = {t: 0, l: .28, dx: Math.cos(a) * 3 * T, dy: Math.sin(a) * 3 * T / 2}; buff(k, s); break; }
    case 'summon': { const p = near(P, 1.4); while (G.sums.length >= RULES.SUM_MAX) G.sums.shift(); const hp = Math.round(S.mhp * .5); G.sums.push({sum: 1, x: p.x, y: p.y, hp, mhp: hp, mul, el: s.el, r: 3.5, iv: .9, tt: rnd() * .5, spd: 4.4, t: s.dur, fl: 0, ph: rnd() * 4, h: 34}); fx('summon', p.x, p.y, {l: .5}); break; }
  }
}
const buff = (k, s) => { P.buffs = P.buffs.filter(b => b.k !== k); P.buffs.push({k, b: s.buff, t: s.dur}); derive(); };
const heal = v => { P.hp = Math.min(S.mhp, P.hp + v); say(P, '+' + v, '#8df0a8'); };
function potion(quiet) { if (P.dead || P.potCd > 0) return; if (P.pots <= 0) { if (!quiet) UI.toast('ยาหมดแล้ว ซื้อเพิ่มได้ที่คุณหมีในหมู่บ้าน'); return; } if (P.hp >= S.mhp) { if (!quiet) UI.toast('HP เต็มแล้ว'); return; } P.pots--; P.potCd = 1.2; SFX('heal'); heal(Math.round(S.mhp * .35)); fx('heal', P.x, P.y); }
function attackBtn() { if (P.dead) return; P.goal = null; P.keep = true; if (!P.tg || P.tg.dead) P.tg = nearest(8, m => m.st === 'chase') || nearest(9); if (!P.tg) UI.toast(MAP.id === 'arena' ? 'ยังไม่มีมอนออกมา' : 'ไม่มีมอนอยู่ใกล้ ๆ เดินไปทางขวาของหมู่บ้านครับ'); }

function autoPlay(dt) {
  P.aT = (P.aT || 0) - dt; if (P.aT > 0) return; P.aT = .3; if (P.hp < S.mhp * .45) potion(true);
  if (!P.tg || P.tg.dead) P.tg = nearest(8, m => m.st === 'chase') || (G.crystal && nearest(14, m => !m.boss && dist(m, G.crystal) < 5)) || nearest(60, m => m.d.lv <= P.lv + 2 && !m.leader) || nearest(60); P.keep = true;
  if (P.act) return; const t = P.tg, close = t && dist(P, t) < skRange({magic: 1}) + 1;
  for (const k of [...JOB().sk].reverse()) {
    const s = DATA.SK[k]; if (P.scd[k] > 0 || P.sp < s.sp || !(P.skl[k] > 0)) continue;
    const ok = s.k === 'heal' ? P.hp < S.mhp * .65 : s.k === 'summon' ? G.sums.length < 4 && close : s.recall ? G.sums.some(q => q.hp < q.mhp * .5) : s.sumbind ? G.sums.length >= 2 && close : s.k === 'buff' || s.k === 'taunt' ? close && !P.buffs.some(b => b.k === k)
      : s.k === 'leap' ? t && dist(P, t) < 2 : s.k === 'aoeSelf' ? inR(P, s.r).length > 1 : close; if (ok && useSkill(k, true)) return;
  }
}
function tickHero(dt, inp) {
  for (const k in P.scd) P.scd[k] -= dt; P.cd -= dt; P.potCd -= dt; P.fl -= dt; let ch = false; for (const b of P.buffs) { b.t -= dt; if (b.t <= 0) ch = true; } if (ch) { P.buffs = P.buffs.filter(b => b.t > 0); derive(); }
  if (P.dead) { P.dt -= dt; P.dieT += dt; if (P.dt <= 0) { PQ.leave(); Object.assign(P, {dead: false, x: MAP.HOME.x, y: MAP.HOME.y, hp: S.mhp, sp: S.msp, buffs: []}); derive(); G.cam = null; fx('holy', P.x, P.y, {l: .6}); } return; }
  const calm = G.t - P.last; P.hp = Math.min(S.mhp, P.hp + S.mhp * dt * (calm > 5 ? .02 : .003)); P.sp = Math.min(S.msp, P.sp + S.msp * dt * (calm > 3 ? .12 : .03 * (JOB().line === 'mage' ? 2 / 3 : 1)));
  if (P.act) { P.act.t += dt; if (P.act.t >= P.act.l) P.act = null; }
  if (P.jump) { const j = P.jump, k = Math.min(dt, j.l - j.t) / j.l; P.x += j.dx * k; P.y += j.dy * k; j.t += dt; if (j.t >= j.l) P.jump = null; MAP.push(P); return; }
  if (P.hp < S.mhp * .35) potion(true); if (P.auto && !inp.x && !inp.y) autoPlay(dt);
  let mx = inp.x, my = inp.y; P.moving = false; if (P.tg && P.tg.dead) P.tg = null;
  if (mx || my) { P.goal = P.q = null; if (!P.auto) { P.tg = null; P.keep = false; } }
  else if (P.tg) {
    const t = P.tg, s = P.q && DATA.SK[P.q], rg = (s ? skRange(s) : S.range) + t.sc * .3, d = dist(P, t);
    if (d > rg) { mx = t.x - P.x; my = (t.y - P.y) * 2; if (P.act) mx = my = 0; } else if (s) { const k = P.q; P.q = null; if (P.sp >= s.sp && !(P.scd[k] > 0)) cast(k, s, t, P.skl[k]); } else if (P.cd <= 0 && !P.act) { basic(t); P.cd = S.delay; }
  } else if (P.goal) { mx = P.goal.x - P.x; my = (P.goal.y - P.y) * 2; P.goal.t += dt; if (Math.hypot(mx, my) < 4 || P.goal.t > 14) { const f = P.goal.f; P.goal = null; mx = my = 0; if (f) f(); } else if (P.goal.f && Math.hypot(mx, my) < 44) { const f = P.goal.f; P.goal = null; mx = my = 0; f(); } }
  const d = Math.hypot(mx, my);
  if (d) {
    if (P.act && P.act.k !== 'hurt' && (inp.x || inp.y)) P.act = null; const v = S.spd * T * dt * Math.min(1, inp.k || 1), ox = P.x, oy = P.y; P.x += mx / d * v; P.y += my / d * v / 2; P.moving = true; P.idle = 0;
    if (Math.abs(mx) > d * .15) P.left = mx < 0; if (Math.abs(my) > d * .2) P.dir = my < 0 ? 1 : 0; P.step = (P.step + v / 5.2) % 8; MAP.push(P);
    if (Math.hypot(P.x - ox, P.y - oy) < v * .3 && !(inp.x || inp.y)) { P.side = (P.side || 1); P.x += -my / d * v * P.side; P.y += mx / d * v / 2 * P.side; MAP.push(P); P.sideT = (P.sideT || 0) + dt; if (P.sideT > .8) { P.side = -P.side; P.sideT = 0; } }   // slide around a tree
  } else P.idle += dt;
}
function tickSums(dt) {
  for (const s of G.sums) {
    s.t -= dt; s.fl -= dt; s.ph += dt * 6; if (s.t <= 0 || s.hp <= 0) { s.gone = true; fx('puff', s.x, s.y); continue; }
    const bind = P.bind > G.t, tg = P.tg && !P.tg.dead && (bind || dist(P.tg, s) < 9) ? P.tg : nearest(8, m => m.st === 'chase', s);
    const go = o => { const dx = o.x - s.x, dy = (o.y - s.y) * 2, d = Math.hypot(dx, dy) || 1, v = Math.min(d, s.spd * T * dt); s.x += dx / d * v; s.y += dy / d * v / 2; s.left = dx < 0; };
    if (tg) { if (dist(tg, s) > s.r + tg.sc * .45) go(tg); else { s.left = tg.x < s.x; s.tt -= dt; if (s.tt <= 0) { s.tt = s.iv; strike(tg, s.mul * (bind ? 1.2 : 1) * 1.5, {magic: 1, el: s.el, sk: 'sm_sprite', sum: 1}); G.fx.push({k: 'zap', x: s.x, y: s.y - 18, x2: tg.x, y2: tg.y - 12, t: 0, l: .14, s: rnd()}); } } }
    else if (dist(P, s) > 2.2) go(P);
    for (const q of G.sums) if (q !== s && dist(q, s) < .9) { s.x += (s.x - q.x || rnd() - .5) * dt * 3; s.y += (s.y - q.y || rnd() - .5) * dt * 3; }
  }
  G.sums = G.sums.filter(s => !s.gone);
}
function tick(dt, inp) {
  G.t += dt; G.shake -= dt; for (const l of G.later) l.t -= dt; const due = G.later.filter(l => l.t <= 0); G.later = G.later.filter(l => l.t > 0); for (const l of due) l.f();
  if (G.combo.t > 0 && (G.combo.t -= dt) <= 0) G.combo.n = 0;
  tickHero(dt, inp); tickSums(dt); PQ.tick(dt); for (const m of G.mobs) tickMob(m, dt); if (MAP.id === 'arena') G.mobs = G.mobs.filter(m => !m.dead || m.die < .5);
  const L = G.mobs.filter(m => !m.dead && Math.abs(m.x - P.x) < 340 && Math.abs(m.y - P.y) < 340);
  for (let i = 0; i < L.length; i++) { for (let j = i + 1; j < L.length; j++) { const a = L[i], b = L[j], dx = b.x - a.x, dy = (b.y - a.y) * 2, d = Math.hypot(dx, dy) || 1, r = .5 * (a.sc + b.sc) * T; if (d < r) { const p = (r - d) * .15; if (!a.boss) { a.x -= dx / d * p; a.y -= dy / d * p / 2; } if (!b.boss) { b.x += dx / d * p; b.y += dy / d * p / 2; } } }
    const a = L[i], dx = a.x - P.x, dy = (a.y - P.y) * 2, d = Math.hypot(dx, dy) || 1, r = (.55 + .4 * a.sc) * T; if (!P.dead && d < r && !a.boss) { a.x += dx / d * (r - d) * .3; a.y += dy / d * (r - d) * .15; }   // keep the hero visible in a crowd
    MAP.push(a, 8); }
  for (const s of G.shots) { const dx = s.t.x - s.x, dy = s.t.y - s.y, d = Math.hypot(dx, dy * 2) || 1, v = s.sp * T * dt; s.l += dt; s.a = Math.atan2(dy, dx); if (d <= v + 4 || s.l > 3) { s.done = true; if (!s.t.dead) s.hit(); } else { s.x += dx / d * v; s.y += dy / d * v; } }
  G.shots = G.shots.filter(s => !s.done);
  for (const q of G.tele) { q.t += dt; if (q.m.dead) q.done = true; else if (q.t >= q.w) { q.done = true; fx('puff', q.x, q.y, {l: .35}); ring(q.x, q.y, q.r, '#ff8a80', .25); if (!P.dead && !P.jump && dist(P, q) <= q.r) bite(q.m, q.mult, true); for (const s of G.sums) if (dist(s, q) <= q.r) hurtSum(s, q.m.atk * q.mult); for (const a of G.allies) if (!a.dead && dist(a, q) <= q.r) PQ.hurt(a, q.m, q.mult); } }
  G.tele = G.tele.filter(q => !q.done);
  for (const d of G.drops) { d.t += dt; const q = dist(d, P); if (d.t > .45 && !P.dead && q < 2.4) { const k = Math.min(1, dt * 9); d.x += (P.x - d.x) * k; d.y += (P.y - d.y) * k; if (q < .6) { d.done = true; if (d.k === 'gear') gotGear(d.v); else if (d.k === 'gold') { SFX('coin'); P.gold += d.v; G.txt.push({x: P.x + 10, y: P.y - 40, im: pixText('+' + d.v + 'G', '#ffe27a'), t: 0}); } else { SFX('item'); P.pots += d.v; UI.toast('เก็บยาได้ ' + d.v + ' ขวด'); } } } }
  G.drops = G.drops.filter(d => !d.done && d.t < (d.k === 'gear' ? 120 : 40));
  for (const f of G.fx) f.t += dt; G.fx = G.fx.filter(f => f.t < f.l); for (const x of G.txt) x.t += dt; G.txt = G.txt.filter(x => x.t < .8);
  stage(); G.sv = (G.sv || 0) + dt; if (G.sv > 5) { G.sv = 0; save(); }
}
