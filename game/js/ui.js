// Buttons, screens and touch input. Everything here is page elements; the game itself is in game.js.
const $ = id => document.getElementById(id), scr = $('screen');
const el = (tag, o = {}, ...kids) => { const e = document.createElement(tag); for (const k in o) k === 'on' ? e.addEventListener('click', o.on) : k === 'html' ? e.innerHTML = o.html : k in e && k !== 'style' ? e[k] = o[k] : e.setAttribute(k, o[k]); e.append(...kids.filter(k => k != null)); return e; };
const ICONS = ['attack', 'bash', 's_bash', 's_whirl', 's_taunt', 'm_bolt', 'm_nova', 'm_thunder', 'a_double', 'a_rain', 'a_leap', 'g_double', 'g_hide', 'g_steal', 'c_heal', 'c_bless', 'c_holy', 'sm_sprite', 'sm_bind', 'sm_recall', 'pot', 'gold', 'atk_fist', 'atk_dagger', 'atk_mace', 'atk_staff', 'atk_bow'];
const icon = (k, z = 56) => { const e = el('span', {className: 'ic'}); e.style.backgroundPosition = -ICONS.indexOf(k) * z + 'px 0'; return e; };
const STN = {str: 'STR พลัง', agi: 'AGI ว่องไว', vit: 'VIT ทนทาน', int: 'INT ปัญญา', dex: 'DEX แม่นยำ', luk: 'LUK โชค'};
const SKD = {bash: 'ตีเป้าหมายเดียวแรงขึ้น', s_bash: 'ฟันเป้าหมายเดียวแรงมาก', s_whirl: 'หมุนฟันรอบตัว', s_taunt: 'เรียกมอนมาหา และเพิ่มพลังป้องกัน 8 วินาที', m_bolt: 'ดาวไฟ แรงใส่เป้าหมายเดียว', m_nova: 'น้ำแข็งรอบตัว ทำให้มอนช้า', m_thunder: 'ฟ้าผ่าเป็นวง', a_double: 'ยิงสองดอกติดกัน',
  a_rain: 'ฝนธนูตกเป็นวง', a_leap: 'กระโดดถอย และยิงเร็วขึ้น 5 วินาที', g_double: 'แทงสองครั้งติดกัน', g_hide: 'พรางตัว คริและหลบเพิ่ม 6 วินาที', g_steal: 'ตีเป็นวงและฉกเหรียญ', c_heal: 'ฟื้น HP', c_bless: 'เพิ่มพลังโจมตีและเวท 15 วินาที', c_holy: 'แสงธาตุศักดิ์สิทธิ์เป็นวง', sm_sprite: 'เรียกภูตไฟฟ้า อยู่ 30 วินาที สูงสุด 6 ตัว', sm_bind: 'ภูตรุมเป้าหมายเดียวและแรงขึ้น 8 วินาที', sm_recall: 'เรียกภูตกลับมาข้างตัวและฟื้น HP ให้ภูต'};
const UI = {stick: null, inp: {x: 0, y: 0, k: 1}, panel: null};
let toastT = 0;
UI.toast = s => { const t = $('toast'); t.innerHTML = ''; t.append(el('span', {textContent: s})); t.classList.add('on'); toastT = 2.4; };

// ---- input: drag = stick, tap = walk or attack, arrows/WASD + space + 1 2 3 on a keyboard
const keys = {}, KEY = {ArrowLeft: 'l', KeyA: 'l', ArrowRight: 'r', KeyD: 'r', ArrowUp: 'u', KeyW: 'u', ArrowDown: 'd', KeyS: 'd'};
addEventListener('keydown', e => {
  if (!G.on || UI.panel) { if (e.key === 'Escape') closePanel(); return; } const k = KEY[e.code]; if (k) { keys[k] = 1; e.preventDefault(); return; } if (e.repeat) return;
  if (e.code === 'Space') { attackBtn(); e.preventDefault(); } if (/^Digit[1-3]$/.test(e.code)) { const s = JOB().sk[e.code[5] - 1]; if (s) useSkill(s); } if (e.code === 'KeyQ') potion(); if (e.code === 'KeyC') charPanel();
});
addEventListener('keyup', e => { const k = KEY[e.code]; if (k) keys[k] = 0; }); addEventListener('blur', () => { for (const k in keys) keys[k] = 0; UI.stick = null; });
const at = e => [e.clientX * V.dpr / V.n, e.clientY * V.dpr / V.n];
cv.addEventListener('pointerdown', e => { if (!G.on || UI.stick) return; const [x, y] = at(e); UI.stick = {id: e.pointerId, x, y, dx: 0, dy: 0, drag: false}; try { cv.setPointerCapture(e.pointerId); } catch (_) {} });
cv.addEventListener('pointermove', e => { const s = UI.stick; if (!s || e.pointerId !== s.id) return; const [x, y] = at(e); s.dx = x - s.x; s.dy = y - s.y; if (Math.hypot(s.dx, s.dy) > 6) s.drag = true; });
const up = e => { const s = UI.stick; if (!s || e.pointerId !== s.id) return; UI.stick = null; if (!s.drag && e.type === 'pointerup') tap(s.x + V.L, s.y + V.T); };
cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up); addEventListener('contextmenu', e => e.preventDefault());
function tap(x, y) {
  if (P.dead) return; for (const o of MAP.npcs) if (Math.abs(x - o.x) < 15 && y > o.y - 50 && y < o.y + 8) { P.tg = null; P.keep = false; P.goal = {x: o.x + (P.x < o.x ? -16 : 16), y: o.y + 8, t: 0, f: () => talk(o)}; return; }
  let b = null, bd = 26; for (const m of G.mobs) if (!m.dead) { const d = Math.hypot(m.x - x, m.y - m.h * .4 - y); if (d < bd * Math.min(1.8, m.sc)) { bd = d; b = m; } } if (b) { P.tg = b; P.keep = true; P.goal = null; return; } P.tg = null; P.keep = false; P.q = null; P.goal = {x, y, t: 0};
}
function readInput() { let x = (keys.r | 0) - (keys.l | 0), y = (keys.d | 0) - (keys.u | 0), k = 1; const s = UI.stick; if (s && s.drag) { x = s.dx; y = s.dy; const d = Math.hypot(x, y); if (d < 5) x = y = 0; } UI.inp = {x, y: s && s.drag ? y : y * 1, k}; return UI.inp; }

// ---- main buttons
function buildHud() {
  $('snd').textContent = SFX.isOff() ? 'เปิดเสียง' : 'ปิดเสียง';   $('hName').textContent = P.name; const box = $('skills'); box.innerHTML = ''; UI.sk = JOB().sk.map(k => { const b = el('button', {className: 'act', 'aria-label': DATA.SK[k].n, on: () => useSkill(k)}, icon(k), el('em'), el('s')); box.append(b); return [k, b]; }); $('bAtk').firstElementChild.style.backgroundPosition = -Math.max(0, ICONS.indexOf('atk_' + JOB().wt)) * 84 + 'px 0'; hud();
}
function hud() {
  const set = (q, a, b) => { const e = document.querySelector(q); e.children[0].style.width = Math.max(0, Math.min(100, a / b * 100)) + '%'; e.children[1].textContent = Math.ceil(a) + ' / ' + b; };
  $('hJob').textContent = 'Lv ' + P.lv + ' ' + JOB().n; set('.hp', P.hp, S.mhp); set('.sp', Math.floor(P.sp), S.msp); set('.xp', P.exp, RULES.need(P.lv)); $('hGold').textContent = P.gold.toLocaleString('en-US'); $('jobUp').hidden = !RULES.canJob(P);
  const cd = (b, l, m, dim) => { b.querySelector('s').style.height = l > 0 ? Math.min(100, l / m * 100) + '%' : '0'; b.classList.toggle('dim', !!dim); }; $('bPot').querySelector('em').textContent = P.pots; cd($('bPot'), P.potCd, 1.2, !P.pots);
  for (const [k, b] of UI.sk) { const l = P.scd[k] || 0; cd(b, l, DATA.SK[k].cd, P.sp < DATA.SK[k].sp); b.querySelector('em').textContent = l > 0 ? Math.ceil(l) : ''; }
  $('auto').setAttribute('aria-pressed', P.auto); const pts = P.pts > 0 || P.spt > 0; $('who').style.background = pts && Math.floor(G.t * 2) % 2 ? '#ffe9a8' : ''; drawMini($('mini'));
  const o = P.dead ? null : MAP.npcs.find(o => dist(o, P) < 2.6), tk = $('talk'); tk.hidden = !o; if (o && UI.near !== o) { UI.near = o; tk.innerHTML = ''; tk.append(el('b', {textContent: o.n}), el('span', {textContent: o.act})); }
  const q = QUEST.cur(), qb = $('quest'), ok = q && QUEST.done(q) || P.hunts.some(h => h.c >= h.n), tx = PQ.on ? PQ.text() : q ? (q.lv && P.lv < q.lv ? q.n + ' · ถึง Lv ' + q.lv + ' ก่อน' : q.talk ? QUEST.goal(q) : QUEST.goal(q) + ' ' + P.qn + '/' + q.c) : P.hunts.length ? 'ใบล่า ' + P.hunts.map(h => h.c + '/' + h.n).join(' · ') : 'รับใบล่าเพิ่มที่พี่กระดาน'; if (qb.textContent !== tx) qb.textContent = tx; qb.classList.toggle('hot', !!ok);
  const B = PQ.on && PQ.bossM && !PQ.bossM.dead ? PQ.bossM : null; $('boss').hidden = !B; if (B) $('boss').querySelector('u').style.width = B.hp / B.mhp * 100 + '%';
  const up = P.bag.some(it => RULES.better(P, it)); $('bagB').classList.toggle('hot', up);
  const z = MAP.inTown(P) ? 'หมู่บ้าน' : MAP.zone(P.x); if (z !== G.zone) { G.zone = z; const e = $('zone'); e.textContent = z; e.classList.add('on'); UI.zt = 2.2; }
}
$('bAtk').onclick = attackBtn; $('bPot').onclick = () => potion(); $('who').onclick = () => charPanel(); $('jobUp').onclick = () => jobPanel(); $('bagB').onclick = () => bagPanel(); $('quest').onclick = () => questPanel(); $('talk').onclick = () => { if (UI.near) talk(UI.near); }; $('snd').onclick = () => { SFX.mute(!SFX.isOff()); $('snd').textContent = SFX.isOff() ? 'เปิดเสียง' : 'ปิดเสียง'; };
$('auto').onclick = () => { P.auto = !P.auto; if (!P.auto) { P.tg = null; P.keep = false; } UI.toast(P.auto ? 'เปิดออโต้ เดินเองได้ทุกเมื่อ' : 'ปิดออโต้'); hud(); };

// ---- sheets
function closePanel() { if (!UI.panel) return; UI.panel.remove(); UI.panel = null; if (P) { save(); hud(); } cv.focus({preventScroll: true}); }
function sheet(title, ...body) {
  const top = UI.panel ? UI.panel.querySelector('.sheet').scrollTop : 0; if (UI.panel) UI.panel.remove(); UI.stick = null;
  const s = el('section', {className: 'sheet', role: 'dialog', 'aria-label': title}, el('header', {}, el('h2', {textContent: title}), el('button', {className: 'px x', textContent: 'ปิด', on: closePanel})), ...body);
  UI.panel = el('div', {className: 'veil'}, s); UI.panel.addEventListener('pointerdown', e => { if (e.target === UI.panel) closePanel(); }); scr.append(UI.panel); s.scrollTop = top;
}
function charPanel() {
  const J = JOB(), n = (k, v) => el('div', {}, el('span', {textContent: k}), el('b', {textContent: v}));
  const stats = RULES.STATS.map(k => { const c = RULES.statCost(P.st[k]), extra = (J.st || {})[k]; return el('div', {className: 'px line'}, el('b', {textContent: STN[k]}), el('span', {textContent: P.st[k] + (extra ? ' +' + extra + ' จากอาชีพ' : '')}), el('button', {className: 'px plus', textContent: '+1 ใช้ ' + c, disabled: P.pts < c, on: () => { P.pts -= c; P.st[k]++; derive(); charPanel(); }})); });
  const skills = J.sk.map(k => { const s = DATA.SK[k], l = P.skl[k] || 0; return el('div', {className: 'px line'}, icon(k), el('div', {}, el('b', {textContent: s.n + ' Lv ' + l}), el('small', {textContent: SKD[k] + ' · SP ' + s.sp + ' · รอ ' + s.cd + ' วิ'})), el('button', {className: 'px plus', textContent: '+1', disabled: P.spt < 1 || l >= RULES.skMax(k), on: () => { P.spt--; P.skl[k] = l + 1; charPanel(); }})); });
  let sure = 0;
  sheet(P.name + ' · ' + J.n + ' Lv ' + P.lv, el('div', {className: 'nums'}, n('ATK', S.atk), n('MATK', S.matk), n('DEF', S.def), n('คริ', Math.round(S.crit * 100) + '%'), n('หลบ', Math.round(S.dodge * 100) + '%'), n('ตีทุก', S.delay.toFixed(2) + ' วิ')),
    el('b', {textContent: 'แต้มสเตตัสเหลือ ' + P.pts}), el('div', {className: 'two'}, el('button', {className: 'px opt', textContent: 'จัดแต้มให้ทั้งหมด', on: () => { RULES.autoStat(P); RULES.autoSkill(P); derive(); charPanel(); }}), el('button', {className: 'px opt', 'aria-pressed': !!P.autoPt, textContent: 'จัดให้ทุกครั้งที่อัป', on: () => { P.autoPt = !P.autoPt; if (P.autoPt) { RULES.autoStat(P); RULES.autoSkill(P); derive(); } charPanel(); }})), ...stats,
    el('b', {textContent: 'แต้มสกิลเหลือ ' + P.spt}), ...skills, RULES.canJob(P) ? el('button', {className: 'px go', textContent: 'เปลี่ยนอาชีพ', on: jobPanel}) : null,
    el('button', {className: 'px go2', textContent: 'กลับหน้าแรก (เซฟไว้ให้แล้ว)', on: () => { closePanel(); save(); title(); }}));
}
// ---- people of the village
function talk(o) { P.goal = null; P.tg = null; P.keep = false; SFX('tap'); ({bear: shopPanel, board: boardPanel, tailor: tailorPanel, master: masterPanel, gate: gatePanel})[o.id](); }
const says = (o, t) => { const c = el('canvas', {width: 40, height: 40}), n = MAP.maps.field.npcs.find(q => q.id === o), q = c.getContext('2d'); if (n.bear) q.drawImage(IMG.mobs, 12, 576 + 10, 40, 40, 0, 0, 40, 40); else q.drawImage(n.sheet, 640 + 12, 2, 40, 40, 0, 0, 40, 40); return el('div', {className: 'says'}, c, el('p', {textContent: t})); };
function shopPanel(tab = 0) {
  if (P.dead) return; const buy = n => el('button', {className: 'px plus', textContent: n + ' ขวด ' + n * 15 + 'G', disabled: P.gold < n * 15, on: () => { P.gold -= n * 15; P.pots += n; SFX('coin'); shopPanel(); }}), junk = P.bag.filter(it => !RULES.better(P, it));
  sheet('ร้านคุณหมี', says('bear', 'ยาอยู่นี่ ของที่ไม่ใช้เอามาขายได้นะ'), el('div', {className: 'px line'}, icon('pot'), el('div', {}, el('b', {textContent: 'ยาฟื้น HP 35%'}), el('small', {textContent: 'มีอยู่ ' + P.pots + ' ขวด · เงิน ' + P.gold + 'G'})), el('span')), el('div', {className: 'two'}, buy(1), buy(5), buy(10), buy(20)),
    el('b', {textContent: 'ขายอุปกรณ์ในกระเป๋า'}), ...(P.bag.length ? [el('button', {className: 'px opt', disabled: !junk.length, textContent: 'ขายทุกชิ้นที่ไม่ดีกว่าของที่ใส่ (' + junk.length + ')', on: () => { for (const it of junk) sell(P.bag.indexOf(it)); shopPanel(); }}), ...P.bag.map((it, i) => gearRow(it, [['ขาย ' + RULES.sellPrice(it) + 'G', () => { sell(i); shopPanel(); }]]))] : [el('small', {textContent: 'ยังไม่มีของให้ขาย'})]));
}
const BN = {atk: 'ATK', matk: 'MATK', def: 'DEF', hp: 'HP', crit: 'คริ'}, SN = {weapon: 'อาวุธ', hat: 'หมวก', top: 'เสื้อ', bot: 'กางเกง'};
const gearText = it => Object.entries(it.b).map(([k, v]) => (BN[k] || k.toUpperCase()) + ' +' + (k === 'crit' ? Math.round(v * 100) + '%' : v)).join(' · ');
function gearRow(it, acts) { return el('div', {className: 'px line gear' + (RULES.better(P, it) ? ' up' : '')}, el('div', {}, el('b', {textContent: it.n}), el('small', {textContent: SN[it.k] + ' · ' + gearText(it) + (RULES.canEq(P, it) ? '' : ' · อาชีพนี้ใช้ไม่ได้') + (RULES.better(P, it) ? ' · ดีกว่าที่ใส่อยู่' : '')})), ...acts.map(([t, f, no]) => el('button', {className: 'px plus', textContent: t, disabled: !!no, on: f}))); }
function bagPanel() {
  sheet('กระเป๋า · ' + P.gold.toLocaleString('en-US') + 'G', el('b', {textContent: 'ที่สวมอยู่'}), ...RULES.SLOT.map(k => P.eq[k] ? gearRow(P.eq[k], [['ถอด', () => { unequip(k); bagPanel(); }]]) : el('div', {className: 'line none'}, el('small', {textContent: SN[k] + ' · ว่าง'}))), el('b', {textContent: 'ในกระเป๋า ' + P.bag.length + '/' + BAG}),
    ...(P.bag.length ? P.bag.map((it, i) => gearRow(it, [['ใส่', () => { equip(i); bagPanel(); }, !RULES.canEq(P, it)]])) : [el('small', {textContent: 'อุปกรณ์ตกจากมอน หัวหน้าฝูงตกบ่อยกว่า ของที่ดีกว่าจะใส่ให้เอง'})]), el('small', {textContent: 'หน้าตาตัวละครไม่เปลี่ยนตามอุปกรณ์ แต่งตัวได้ฟรีที่ช่างเย็บปุย'}));
}
function questRow(q) { const done = QUEST.done(q), p = QUEST.prize(q); return el('div', {className: 'px line gear' + (done ? ' up' : '')}, el('div', {}, el('b', {textContent: q.n}), el('small', {textContent: QUEST.goal(q) + (q.talk ? '' : ' ' + P.qn + '/' + q.c) + (q.lv && P.lv < q.lv ? ' · ทำได้ตอน Lv ' + q.lv : '')}), el('small', {textContent: 'รางวัล ' + p.gold + 'G' + (p.exp ? ' · EXP ' + p.exp : '')})), done ? el('button', {className: 'px plus', textContent: 'รับรางวัล', on: () => { QUEST.claim(); questPanel(); }}) : el('span')); }
const huntRow = (h, i, again) => el('div', {className: 'px line gear' + (h.c >= h.n ? ' up' : '')}, el('div', {}, el('b', {textContent: 'ใบล่า ' + (h.lead ? 'หัวหน้า' : '') + MOBN(h.t)}), el('small', {textContent: h.c + '/' + h.n + ' · ' + h.gold + 'G · EXP ' + h.exp})), h.c >= h.n ? el('button', {className: 'px plus', textContent: 'รับรางวัล', on: () => { QUEST.claimHunt(i); again(); }}) : el('button', {className: 'px plus low', textContent: 'ทิ้ง', on: () => { P.hunts.splice(i, 1); again(); }}));
function questPanel() { const q = QUEST.cur(); sheet('เควสต์', PQ.on ? el('p', {className: 'note', textContent: 'ประตูม่วง: ' + PQ.text()}) : null, q ? questRow(q) : el('p', {className: 'note', textContent: 'จบเรื่องช่วงแรกแล้ว รับใบล่าหรือเข้าประตูม่วงซ้ำได้เรื่อยๆ'}), el('b', {textContent: 'ใบล่า ' + P.hunts.length + '/3'}), ...(P.hunts.length ? P.hunts.map((h, i) => huntRow(h, i, questPanel)) : [el('small', {textContent: 'รับได้ที่พี่กระดานในหมู่บ้าน'})])); }
function boardPanel() {
  const q = QUEST.cur(); if (q && q.talk) QUEST.claim(); const c = QUEST.cur(), say = q && q.talk ? q.say : c ? c.say : 'เก่งมาก ตอนนี้ทุ่งสงบลงเยอะ มีใบล่าให้ทำเรื่อยๆ นะ', L = QUEST.offers();
  sheet('พี่กระดาน', says('board', say), c ? questRow(c) : null, el('b', {textContent: 'ใบล่าวันนี้ (ถือได้ 3 ใบ)'}), ...L.map((h, i) => el('div', {className: 'px line gear'}, el('div', {}, el('b', {textContent: (h.lead ? 'หัวหน้า' : '') + MOBN(h.t) + ' ' + h.n + ' ตัว'}), el('small', {textContent: h.gold + 'G · EXP ' + h.exp})), el('button', {className: 'px plus', textContent: 'รับ', disabled: P.hunts.length >= 3, on: () => { QUEST.take(i); boardPanel(); }}))),
    ...(P.hunts.length ? [el('b', {textContent: 'ใบที่ถืออยู่'}), ...P.hunts.map((h, i) => huntRow(h, i, boardPanel))] : []));
}
function masterPanel() { if (RULES.canJob(P)) return jobPanel(); sheet('ปรมาจารย์อาชีพ', says('master', P.job === 'novice' ? 'ยังเร็วไปหน่อย ถึง Lv 10 เมื่อไรมาเลือกอาชีพได้ ตอนนี้เจ้า Lv ' + P.lv : 'ทางของ' + JOB().n + 'เหมาะกับเจ้าดี ฝึกให้ชำนาญเถอะ')); }
function gatePanel() { const ok = P.lv >= PQ.LV; sheet('ผู้เฝ้าประตูม่วง', says('gate', ok ? 'หลังประตูคือวังราชาเห็ดพองลม มีเพื่อนสามคนรอไปด้วย พร้อมแล้วก็เข้าได้เลย' : 'ข้างในอันตราย ถึง Lv 8 ก่อนแล้วค่อยมา ตอนนี้เจ้า Lv ' + P.lv), el('ol', {className: 'steps'}, el('li', {textContent: 'ปราบเห็ดเก็บกุญแจ 10 ดอก'}), el('li', {textContent: 'ปกป้องคริสตัล 40 วินาที'}), el('li', {textContent: 'ปราบราชาเห็ดพองลม'})), el('small', {textContent: 'รางวัล 600G และอุปกรณ์เหล็กขิง 1 ชิ้น เข้าซ้ำได้'}), el('button', {className: 'px go', disabled: !ok, textContent: 'เข้าประตูม่วง', on: async () => { closePanel(); await PQ.enter(); buildHud(); }})); }

// ---- wardrobe: used when making a character and at the tailor
const TABS = [['ผม', [['ทรงผม', 'hair', 'body'], ['สีผม', 'hairC']]], ['หน้า', [['ดวงตา', 'eyes', 'head'], ['สีตา', 'eyeC'], ['สีผิว', 'skinC'], ['บนหน้า', 'face', 'head']]], ['ชุด', [['ขาและถุงเท้า', 'body', 'body'], ['สีเสื้อ', 'top'], ['สีท่อนล่าง', 'bot'], ['ผ้าพันคอ', 'scarfC'], ['รองเท้า', 'shoe']]], ['หมวก', [['บนหัว', 'hat', 'hat']]], ['ข้างหลัง', [['ติดหลัง', 'back', 'back']]]];
const CROP = {body: [8, 6, 48, 48], head: [20, 11, 24, 24], hat: [12, 0, 40, 40], back: [0, 0, 64, 64]};
function wardrobe(look, job, change) {
  let tab = 0; const bar = el('div', {className: 'tabs', role: 'tablist'}), box = el('div', {className: 'col'}), all = el('div', {className: 'col'}, box); let run = 0;
  const set = (k, i) => { look[k] = i; SFX('tap'); change(); };
  const group = ([label, key, crop], id) => {
    const list = LOOKS[key], opts = el('div', {className: 'opts'}), press = () => [...opts.children].forEach((b, j) => b.setAttribute('aria-pressed', look[key] === j));
    list.forEach((o, i) => { let b; if (crop) { const [x, y, w, h] = CROP[crop], c = el('canvas', {width: w, height: h, 'aria-hidden': 'true'}); b = el('button', {className: 'px pic'}, c, el('small', {textContent: o[1] || o[0]})); dress(job(), fixLook({...look, [key]: i}), 640 + x, y, w, h).then(s => { if (run === id) c.getContext('2d').drawImage(s, 0, 0); }); }
      else if (!o) b = el('button', {className: 'px opt', textContent: 'สีเดิม'}); else { b = el('button', {className: 'px sw', 'aria-label': label + ' สีที่ ' + (i + 1)}); const n = o.length; b.style.setProperty('--a', o[n - 1]); b.style.setProperty('--b', o[Math.max(0, n - 2)]); b.style.setProperty('--c', o[Math.max(0, n - 3)]); }
      b.onclick = () => { set(key, i); press(); }; b.dataset.k = key + i; opts.append(b); }); press(); return el('div', {className: 'row'}, el('span', {textContent: label}), opts);
  };
  const paint = () => { const id = ++run; bar.innerHTML = ''; TABS.forEach(([n], i) => bar.append(el('button', {className: 'px opt', role: 'tab', 'aria-selected': i === tab, 'aria-pressed': i === tab, textContent: n, on: () => { tab = i; paint(); }}))); box.innerHTML = ''; box.append(...TABS[tab][1].map(g => group(g, id))); };
  const mix = () => { for (const k in LOOK0) look[k] = Math.floor(Math.random() * LOOKS[k].length); for (const [k, p] of [['face', .6], ['back', .5], ['eyes', .4], ['top', .4], ['bot', .4], ['shoe', .5]]) if (Math.random() < p) look[k] = 0; change(); paint(); };
  all.append(el('div', {className: 'two'}, el('button', {className: 'px opt', textContent: 'สุ่มให้หน่อย', on: () => { SFX('item'); mix(); }}), el('button', {className: 'px opt', textContent: 'กลับเป็นแบบแรก', on: () => { Object.assign(look, LOOK0); change(); paint(); }}))); paint(); all.repaint = paint; all.bar = bar; return all;
}
function tailorPanel() {
  const look = {...P.look}, cap = el('canvas', {id: 'look', className: 'px', width: 100, height: 60, 'aria-label': 'ตัวอย่างตัวละคร'}); cap.style.cssText = 'width:300px;height:180px';
  const room = wardrobe(look, () => P.job, () => {}); sheet('ช่างเย็บปุย', el('div', {className: 'stick'}, cap, room.bar), room, el('div', {className: 'two foot'}, el('button', {className: 'px go2', textContent: 'ไม่เอา', on: closePanel}), el('button', {className: 'px go', textContent: 'ใส่ชุดนี้', on: async () => { P.look = fixLook(look); P.sheet = await heroSheet(P.job, P.look); fx('level', P.x, P.y, {l: .6}); SFX('job'); closePanel(); }}))); show(cap, look, () => P.job);
}
function jobCard(j, look, pressed, on) {
  const c = el('canvas', {width: 48, height: 48}); dress(j, fixLook(look), 648, 6, 48, 48).then(s => c.getContext('2d').drawImage(s, 0, 0)); return el('button', {className: 'px job', 'aria-pressed': pressed, on, 'data-j': j}, c, el('b', {textContent: DATA.JOB[j].n}), el('small', {textContent: DATA.JOB[j].d.split(' · ')[0]}));
}
function jobPanel() { sheet('เลือกอาชีพ', says('master', 'ถึงเวลาแล้ว เลือกทางที่ใจชอบ เลือกได้ครั้งเดียวนะ'), el('div', {className: 'jobs'}, ...DATA.JOB.novice.next.map(j => jobCard(j, P.look, false, async () => { await changeJob(j); closePanel(); buildHud(); UI.toast('เป็น' + DATA.JOB[j].n + 'แล้ว!'); })))); }

// ---- first screens
function page(...kids) { G.on = false; SFX.song('town'); $('hud').hidden = true; UI.panel = null; scr.innerHTML = ''; const p = el('div', {className: 'page'}, ...kids); scr.append(p); return p; }
async function enter(data) { await start(data); scr.innerHTML = ''; $('hud').hidden = false; UI.near = null; buildHud(); fit(); cv.focus({preventScroll: true}); if (G.noSave) UI.toast('เบราว์เซอร์นี้ไม่ให้เซฟ ปิดหน้าแล้วจะเริ่มใหม่'); }
function title() {
  const s = readSave(), cap = el('canvas', {id: 'look', className: 'px', width: 100, height: 72, 'aria-hidden': 'true'}); cap.style.cssText = 'width:300px;height:216px';
  page(el('h1', {html: 'Cloudling Arcana<br>ฉบับใหม่'}), el('p', {className: 'sub', textContent: 'เฟสแรก · Lv 1–10 หมู่บ้าน ทุ่งปุยฝ้าย ป่าเห็ด และราชาเห็ดพองลม'}), el('div', {className: 'col'}, cap,
    s ? el('button', {className: 'px go', textContent: `เล่นต่อ: ${s.name} · ${DATA.JOB[s.job].n} Lv ${s.lv}`, on: () => enter(s)}) : null, el('button', {className: s ? 'px go2' : 'px go', textContent: 'สร้างตัวละครใหม่', on: () => create()}), s ? el('span', {className: 'sub', textContent: 'มีตัวละครได้ทีละหนึ่งตัว สร้างใหม่แล้วตัวเดิมจะถูกแทนที่'}) : null));
  scr.firstChild.classList.add('mid'); show(cap, s ? s.look : LOOK0, () => s ? s.job : 'novice');
}
let showId = 0;
function show(c, look, job, big) {                                  // hero on a patch of grass, turning and showing the moves
  const id = ++showId, q = c.getContext('2d'); let t0 = performance.now(), sh = null, cur = '';
  (function f(now) { if (id !== showId || !c.isConnected) return; requestAnimationFrame(f); const key = job() + JSON.stringify(look); if (key !== cur) { cur = key; heroSheet(job(), look).then(s => { if (key === cur) sh = s; }); } if (!sh) return;
    const t = (now - t0) / 1000 % 9.6, w = c.width, h = c.height; q.imageSmoothingEnabled = false; q.drawImage(IMG.ground, 300, 724, w, h, 0, 0, w, h); let fr, d = 0, left = false;
    if (t < 4.8) { const s = Math.floor(t / 1.2); d = s === 1 || s === 2 ? 1 : 0; left = s > 1; fr = Math.floor(t * 11) % 8; } else if (t < 6) fr = t % 1.4 > .7 ? 8 : 10; else if (t < 7.8) { const k = (t - 6) % .9; fr = k < .5 ? 11 + Math.floor(k / .5 * 6) : 10; } else { const k = (t - 7.8) % .9; fr = k < .55 ? 17 + Math.floor(k / .55 * 6) : 10; }
    q.fillStyle = 'rgba(29,47,60,.34)'; for (let j = -4; j <= 4; j++) { const v = Math.round(9 * Math.sqrt(1 - (j / 4.6) ** 2)); q.fillRect(w / 2 - v, h - 12 + j, v * 2, 1); } q.save(); q.translate(w / 2, h - 10); if (left) q.scale(-1, 1); q.drawImage(sh, fr * 64, d * 64, 64, 64, -32, -53, 64, 64); q.restore();
  })(t0);
}
function create() {
  const look = {...LOOK0, hat: 1}; let job = 'novice'; const cap = el('canvas', {id: 'look', className: 'px', width: 100, height: 64, 'aria-label': 'ตัวอย่างตัวละคร'}); cap.style.cssText = 'width:300px;height:192px';
  const name = el('input', {type: 'text', maxLength: 14, placeholder: 'ตั้งชื่อตัวละคร', 'aria-label': 'ชื่อตัวละคร', autocomplete: 'off'}), box = el('div', {className: 'col'}), kind = el('div', {className: 'row'}), room = wardrobe(look, () => job, () => {});
  const kinds = () => { kind.innerHTML = ''; kind.append(el('span', {textContent: 'เริ่มแบบไหน'}), el('div', {className: 'opts'}, el('button', {className: 'px opt', 'aria-pressed': job === 'novice', textContent: 'มือใหม่ Lv 1', on: () => { job = 'novice'; kinds(); room.repaint(); }}), el('button', {className: 'px opt', 'aria-pressed': job !== 'novice', textContent: 'ลองอาชีพเลย Lv 10', on: () => { if (job === 'novice') job = 'swordman'; look.hat = 0; kinds(); room.repaint(); }})));
    if (job !== 'novice') kind.append(el('div', {className: 'jobs'}, ...DATA.JOB.novice.next.map(j => jobCard(j, look, job === j, () => { job = j; for (const q of kind.querySelectorAll('.job')) q.setAttribute('aria-pressed', q.dataset.j === j); room.repaint(); })))); };
  kinds(); const go = el('button', {className: 'px go', textContent: 'เริ่มเล่น', on: () => { go.disabled = true; const d = RULES.create({name: name.value.trim() || 'คลาวด์ลิง', look: {...look}, job}); if (job !== 'novice') { d.qi = QUEST.list.findIndex(q => q.boss); RULES.autoStat(d); RULES.autoSkill(d); } enter(d); }});
  box.append(name, el('div', {className: 'stick'}, cap, room.bar), room, kind, go, el('button', {className: 'px go2', textContent: 'ย้อนกลับ', on: title}));
  const p = page(el('h1', {textContent: 'สร้างตัวละคร'}), el('p', {className: 'sub', textContent: 'เปลี่ยนทีหลังได้ฟรีที่ช่างเย็บปุยในหมู่บ้าน'}), box); show(cap, look, () => job); p.scrollTop = 0;
}

// ---- loop
let last = 0, hudT = 0;
function loop(t) {
  requestAnimationFrame(loop); const dt = Math.min(.05, (t - last) / 1000 || 0); last = t; if (!G.on) return; if (!UI.panel) tick(dt, readInput());
  if (!G.cam) G.cam = {x: P.x, y: P.y}; const k = Math.min(1, dt * 7); G.cam.x += (P.x - G.cam.x) * k; G.cam.y += (P.y - G.cam.y) * k; draw();
  hudT -= dt; if (hudT <= 0) { hudT = .1; hud(); } if (toastT > 0 && (toastT -= dt) <= 0) $('toast').classList.remove('on'); if (UI.zt > 0 && (UI.zt -= dt) <= 0) $('zone').classList.remove('on');
}
addEventListener('resize', fit); addEventListener('pagehide', save); document.addEventListener('visibilitychange', () => { if (document.hidden) save(); });
loadArt().then(() => { document.documentElement.style.setProperty('--icons', `url("${IMG.icons.src}")`); document.querySelectorAll('#hud .ic[data-i]').forEach(e => { const z = e.closest('.big') ? 84 : e.closest('#purse') ? 28 : 56; e.style.backgroundPosition = -ICONS.indexOf(e.dataset.i) * z + 'px 0'; }); fit(); title(); requestAnimationFrame(loop); })
  .catch(e => { scr.innerHTML = ''; scr.append(el('p', {className: 'page', textContent: 'เปิดเกมไม่ได้: ' + e.message})); });
