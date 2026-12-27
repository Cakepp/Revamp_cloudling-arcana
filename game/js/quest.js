// Phase one content: the story quests, the notice-board hunts, and the party quest behind the purple gate.
// Kill counts and rewards use the old game's notice-board formula (RULES.huntOf), boss numbers are the old game's.
const MOBN = t => DATA.MOB[t].n;
const QUEST = {
  list: [
    {n: 'ทำความรู้จักหมู่บ้าน', d: 'ไปคุยกับพี่กระดานข้างป้ายประกาศในหมู่บ้าน', talk: 'board', gold: 60, exp: 0, say: 'มาใหม่ใช่ไหม ช่วงนี้มีฝุ่นไพ่ปลิวมาจากฟ้า สัตว์ตัวเล็กโดนเข้าก็กลายเป็นมอนหมดเลย ตีให้ฝุ่นหลุดแล้วมันจะกลับเป็นตัวเดิมเอง'},
    {n: 'ฝุ่นไพ่บนทุ่งปุยฝ้าย', t: 'jelly', c: 10, say: 'เริ่มจากเจลโลพิพทางขวาของหมู่บ้านนะ ตัวนิ่มๆ สีเขียวมินต์'},
    {n: 'กลิ่นสตรอว์เบอร์รี', t: 'pjelly', c: 15, say: 'ตัวสีชมพูอยู่ลึกเข้าไปหน่อย มันชอบชาร์จ เห็นวงแดงเมื่อไรให้เดินออก'},
    {n: 'ตัวที่ใส่มงกุฎ', lead: 1, c: 1, say: 'แต่ละฝูงมีหัวหน้าใส่มงกุฎ มงกุฎนั่นคือเศษไพ่ เก็บกลับมาให้ได้สักชิ้น'},
    {n: 'เข้าป่าเห็ดพองลม', t: 'mush', c: 20, say: 'เศษไพ่ชี้ไปทางป่าเห็ดด้านตะวันออก ระวังมัชโบ มันเดินเตาะแตะแต่ตีเจ็บ'},
    {n: 'หมวกสีม่วง', t: 'bmush', c: 20, say: 'เห็ดหมวกม่วงแข็งแรงกว่า แปลว่าใกล้ต้นตอของฝุ่นแล้ว'},
    {n: 'ราชาเห็ดพองลม', boss: 1, c: 1, lv: 8, say: 'ผู้เฝ้าประตูม่วงมุมล่างซ้ายของหมู่บ้านรู้ว่าราชาอยู่ไหน ถึง Lv 8 แล้วไปหาได้เลย'},
    {n: 'ทางของตัวเอง', job: 1, c: 1, lv: 10, say: 'เก่งขนาดนี้แล้วไปหาปรมาจารย์อาชีพที่ Lv 10 เลือกทางของตัวเองได้เลย'}],
  cur() { return QUEST.list[P.qi] || null; },
  goal(q) { return q.t ? 'ปราบ' + MOBN(q.t) : q.lead ? 'ปราบหัวหน้าฝูงตัวไหนก็ได้' : q.boss ? 'ปราบราชาเห็ดพองลม' : q.job ? 'เปลี่ยนอาชีพที่ปรมาจารย์' : q.d; },
  prize(q) { if (q.t) return RULES.huntOf(q.t, q.c); if (q.lead) return {exp: Math.round(RULES.need(P.lv) * .04), gold: 3 * (40 + 3 * 12)}; return {exp: q.exp || 0, gold: q.gold || 100}; },
  done(q) { return q.talk ? false : P.qn >= q.c; },
  bump(ok) { const q = QUEST.cur(); if (!q || QUEST.done(q) || !ok(q)) return; P.qn++; if (QUEST.done(q)) { SFX('quest'); UI.toast('ภารกิจสำเร็จ แตะแถบเควสต์เพื่อรับรางวัล'); } },
  kill(m) {
    QUEST.bump(q => q.t === m.t && !m.leader || q.lead && m.leader || q.boss && m.boss || q.t === m.t && m.leader);
    for (const h of P.hunts) if (h.c < h.n && h.t === m.t && (!h.lead || m.leader)) { h.c++; if (h.c === h.n) { SFX('quest'); UI.toast('ใบล่า ' + MOBN(h.t) + ' ครบแล้ว รับรางวัลได้ในหน้าเควสต์'); } }
  },
  job() { QUEST.bump(q => q.job); },
  pay(r, s) { P.gold += r.gold; const up = RULES.gain(P, r.exp); SFX('quest'); fx('holy', P.x, P.y, {l: .6}); UI.toast((s || 'ได้รางวัล ') + r.gold + 'G' + (r.exp ? ' · EXP ' + r.exp : '')); if (up) levelUp(); save(); },
  claim() { const q = QUEST.cur(); if (!q || !(QUEST.done(q) || q.talk)) return; const r = QUEST.prize(q); P.qi++; P.qn = 0; if (QUEST.cur() && QUEST.cur().job && P.job !== 'novice') P.qn = 1; QUEST.pay(r); },
  claimHunt(i) { const h = P.hunts[i]; if (!h || h.c < h.n) return; P.hunts.splice(i, 1); QUEST.pay(h); },
  offers() { if (!P.offer || !P.offer.length) P.offer = RULES.offers(P, Math.random); return P.offer; },
  take(i) { if (P.hunts.length >= 3) return; P.hunts.push(P.offer.splice(i, 1)[0]); SFX('item'); save(); },
  mark(id) { const q = QUEST.cur(); if (id === 'board') return q && (q.talk || QUEST.done(q)) || P.hunts.some(h => h.c >= h.n) ? '!' : ''; if (id === 'gate') return q && q.boss && P.lv >= q.lv ? '!' : ''; if (id === 'master') return RULES.canJob(P) ? '!' : ''; return ''; },
};

// ---- party quest: 1 collect 10 keys, 2 guard the crystal for 40 s, 3 the mushroom king
const PQ = {
  on: false, KEYS: 10, GUARD: 40, HP: 1500, LV: 8,
  team: [{n: 'ปุกปุย', job: 'swordman', look: {hair: 3, hairC: 1, scarfC: 1, body: 2, hat: 0}}, {n: 'โมจิ', job: 'acolyte', look: {hair: 5, hairC: 5, scarfC: 7, eyes: 1, hat: 0}}, {n: 'ถั่วแดง', job: 'ranger', look: {hair: 4, hairC: 3, scarfC: 2, body: 1, hat: 0}}],
  async enter() {
    const sheets = await Promise.all(PQ.team.map(a => heroSheet(a.job, a.look))); MAP.use('arena'); const c = MAP.ring; Object.assign(G, {mobs: [], sums: [], drops: [], shots: [], tele: [], later: [], cam: null, zone: ''});
    Object.assign(P, {x: c.x, y: c.y + 70, tg: null, goal: null, act: null, hp: S.mhp, sp: S.msp}); P.q = null;
    G.allies = PQ.team.map((a, i) => { const J = DATA.JOB[a.job]; return {ally: 1, ...a, J, sheet: sheets[i], x: c.x - 60 + i * 60, y: c.y + 96, hp: Math.round(S.mhp * 1.2), mhp: Math.round(S.mhp * 1.2), atk: Math.round(S.atk * .6 + S.matk * .2 + 8), dir: 1, left: false, step: 0, idle: i, cd: 1, fl: 0, act: null, h: 44, buffs: []}; });
    G.crystal = null; Object.assign(PQ, {on: true, st: 1, keys: 0, t: 0, wave: 0, spawnT: 1, bossM: null}); UI.toast('ด่าน 1: ปราบเห็ดให้ได้กุญแจ 10 ดอก'); SFX('gate');
  },
  add(t, far) { const c = MAP.ring, a = rnd() * 6.283, k = far ? .95 : .4 + rnd() * .5, m = mkMob(t, c.x + Math.cos(a) * c.r * k, c.y + Math.sin(a) * c.r / 2 * k, -1, false); m.st = 'chase'; G.mobs.push(m); fx('puff', m.x, m.y); return m; },
  text() { return !PQ.on ? '' : PQ.st === 1 ? 'กุญแจ ' + PQ.keys + '/' + PQ.KEYS : PQ.st === 2 ? 'ปกป้องคริสตัลอีก ' + Math.ceil(PQ.GUARD - PQ.t) + ' วิ' : PQ.st === 3 ? 'ปราบราชาเห็ดพองลม' : 'ชนะแล้ว!'; },
  tick(dt) {
    if (!PQ.on || P.dead) { for (const a of G.allies) if (!PQ.on) a.moving = false; return; } PQ.t += dt; PQ.spawnT -= dt; const alive = G.mobs.filter(m => !m.dead).length;
    if (PQ.st === 1) { if (PQ.spawnT <= 0 && alive < 10) { PQ.spawnT = .8; PQ.add(['mush', 'mush', 'bmush'][ri(0, 2)]); } }
    else if (PQ.st === 2) { if (PQ.spawnT <= 0) { PQ.spawnT = 4; for (let i = 0; i < 4; i++) if (alive + i < 14) PQ.add(rnd() < .5 ? 'mush' : 'bmush', true); } if (PQ.t >= PQ.GUARD) { for (const m of G.mobs) if (!m.dead) { m.dead = true; m.die = 0; fx('puff', m.x, m.y); } G.crystal = null; PQ.next(3); } }
    else if (PQ.st === 4 && PQ.t > 6) { PQ.leave(); UI.toast('กลับถึงหมู่บ้านแล้ว'); return; }
    for (const a of G.allies) PQ.ally(a, dt);
  },
  next(n) {
    PQ.st = n; PQ.t = 0; PQ.spawnT = 1; SFX('gate');
    if (n === 2) { for (const m of G.mobs) if (!m.dead) { m.dead = true; m.die = 0; fx('puff', m.x, m.y); } const c = MAP.ring; G.crystal = {crystal: 1, x: c.x, y: c.y, hp: PQ.HP, mhp: PQ.HP, fl: 0, h: 60, sc: 1}; UI.toast('ด่าน 2: อย่าให้คริสตัลแตก 40 วินาที'); }
    if (n === 3) { const c = MAP.ring, m = mkMob('mushking', c.x, c.y - 40, -1, false); m.st = 'chase'; m.cyc = 3.4; m.alt = 0; G.mobs.push(m); PQ.bossM = m; fx('level', m.x, m.y, {l: .9}); G.shake = .4; UI.toast('ด่าน 3: ราชาเห็ดพองลมมาแล้ว ดูวงแดงให้ดี'); }
  },
  kill(m) { if (!PQ.on) return; if (PQ.st === 1 && !m.boss && ++PQ.keys >= PQ.KEYS) PQ.next(2); if (m.boss) PQ.win(m); },
  win(m) {
    PQ.st = 4; PQ.t = 0; PQ.bossM = null; G.tele = []; for (const o of G.mobs) if (!o.dead) { o.dead = true; o.die = 0; fx('puff', o.x, o.y); } P.gold += 600;
    let it = null; for (let i = 0; i < 40 && !(it && RULES.better(P, it)); i++) it = RULES.rollGear(P, 1, rnd, RULES.SLOT[ri(0, 3)]); drop(m, 'gear', it); for (let i = 0; i < 8; i++) fx('level', m.x + ri(-60, 60), m.y + ri(-30, 30), {l: .8}); UI.toast('ชนะราชาเห็ด! ได้ 600G กับอุปกรณ์ 1 ชิ้น'); save();
  },
  fail(why) { if (!PQ.on || PQ.st === 4) return; PQ.on = false; G.tele = []; UI.toast(why + ' ลองใหม่ได้ที่ประตูม่วง'); if (!P.dead) PQ.leave(); },
  leave() { PQ.on = false; if (MAP.id !== 'arena') return; const got = G.drops.filter(d => d.k === 'gear'); MAP.use('field'); Object.assign(G, {allies: [], crystal: null, sums: [], drops: [], shots: [], tele: [], cam: null, zone: ''}); Object.assign(P, {x: 176, y: 652, tg: null, goal: null, act: null}); for (const d of got) gotGear(d.v); spawn(); fx('summon', P.x, P.y, {l: .5}); save(); },
  // the king: every 3.4 s a circle under each hero, then three helpers, in turns
  boss(m, dt) {
    m.cyc -= dt; if (m.cyc > 0) return; m.cyc = 3.4; m.busy = .6; if (m.alt++ % 2 === 0) for (const f of [P, ...G.allies]) { if (!f.dead) G.tele.push({x: f.x, y: f.y, r: 1.8, t: 0, w: 1.2, m, mult: 1.4}); } else for (let i = 0; i < 3 && G.mobs.filter(o => !o.dead).length < 13; i++) { const q = PQ.add('mush'); q.x = m.x + (i - 1) * 50; q.y = m.y + 30; }
  },
  hurt(a, m, mult) { if (a.dead) return; const x = RULES.mobHit(P, S, m.d, m.atk, mult, rnd); a.hp -= x; a.fl = .16; say(a, x, '#ffb0b0'); if (a.hp <= 0) { a.hp = 0; a.dead = true; a.dieT = 0; a.up = 10; } },
  crack(c, m, mult) { const x = Math.max(1, Math.round(m.atk * mult)); c.hp -= x; say(c, x, '#d2b8ff'); if (c.hp <= 0) { c.dead = true; G.crystal = null; fx('puff', c.x, c.y); PQ.fail('คริสตัลแตก'); } },
  ally(a, dt) {
    a.fl -= dt; a.cd -= dt; a.moving = false; if (a.act && (a.act.t += dt) >= a.act.l) a.act = null; if (a.dead) { a.dieT += dt; a.up -= dt; if (a.up <= 0) { a.dead = false; a.hp = a.mhp * .5; fx('heal', a.x, a.y); } return; }
    const J = a.J, rg = J.range, look = o => { const dx = o.x - a.x; if (Math.abs(dx) > 1) a.left = dx < 0; a.dir = o.y < a.y - 2 ? 1 : 0; };
    const go = (x, y) => { const dx = x - a.x, dy = (y - a.y) * 2, d = Math.hypot(dx, dy); if (d < 3) return; const v = 3.9 * T * dt; a.x += dx / d * v; a.y += dy / d * v / 2; a.moving = true; a.idle = 0; if (Math.abs(dx) > d * .15) a.left = dx < 0; if (Math.abs(dy) > d * .2) a.dir = dy < 0 ? 1 : 0; a.step = (a.step + v / 5.2) % 8; MAP.push(a); };
    const d = G.tele.find(q => dist(q, a) < q.r + .2); if (d && d.t > .35) { let x = a.x - d.x, y = (a.y - d.y) * 2; const k = Math.hypot(x, y) || 1; if (k < 2) { x = a.n === 'โมจิ' ? 1 : -1; y = 1; } go(a.x + x / k * 60, a.y + y / k * 30); return; }
    if (a.job === 'acolyte' && a.cd <= 0) { const s = [P, ...G.allies].filter(f => !f.dead && f.hp < (f === P ? S.mhp : f.mhp) * .6).sort((p, q) => p.hp - q.hp)[0]; if (s && dist(s, a) < 7) { a.cd = 4; look(s); a.act = {k: 'cast', t: 0, l: .45}; const v = Math.round(S.mhp * .16); later(.2, () => { if (s === P) { if (!P.dead) heal(v); } else if (!s.dead) { s.hp = Math.min(s.mhp, s.hp + v); say(s, '+' + v, '#8df0a8'); } fx('heal', s.x, s.y); }); return; } }
    const t = nearest(14, m => m.st === 'chase', G.crystal && a.job === 'swordman' ? G.crystal : a); a.idle += dt; if (!t) { if (dist(a, P) > 3) go(P.x, P.y); return; }
    if (dist(a, t) > rg + t.sc * .4) { if (!a.act) go(t.x, t.y); return; }
    if (a.cd <= 0) { a.cd = J.delay * 1.15; look(t); a.act = {k: 'atk', t: 0, l: .45}; const hit = () => { if (t.dead) return; const x = Math.max(1, Math.round(a.atk * (.9 + rnd() * .2) * (1 - RULES.DR(t.d.def, P.lv)))); t.hp -= x; t.fl = .12; say(t, x, '#cfe6ff'); fx(J.proj === 'arrow' ? 'arrow' : 'hit', t.x, t.y + 1, {l: .3}); if (t.hp <= 0) kill(t); }; later(.18, () => { if (J.proj) G.shots.push({x: a.x, y: a.y, z: 20, t, kind: J.proj, hit, sp: 14, l: 0}); else hit(); }); }
  },
};
