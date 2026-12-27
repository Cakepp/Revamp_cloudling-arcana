// Picture loading and exact-colour recolouring. ART (made by tools/pack.js) holds data URIs in the one-file build.
const ART_SRC = p => (typeof ART !== 'undefined' && ART[p]) || 'assets/' + p;
const IMG = {};
const loadImg = p => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('โหลดภาพไม่ได้: ' + p)); i.src = ART_SRC(p); });
const DYE = [['#8d8698', '#c9c2cc', '#ece8ea', '#ffffff'], ['#22202e', '#353244', '#4d495e', '#77718c'], ['#7a2438', '#a93649', '#d85a62', '#f59a92'], ['#8a4a1c', '#c4742c', '#eda24a', '#ffd286'], ['#94701e', '#d2a638', '#f5d25e', '#fff0a6'],
  ['#24523a', '#3d8050', '#69ac64', '#a8d88a'], ['#1f5c68', '#2f8a94', '#5cbcbc', '#a4e6da'], ['#263a6e', '#3f62a8', '#6a94d6', '#a8caf4'], ['#44306e', '#6a4fa2', '#9676cf', '#c7adf0'], ['#8a3560', '#c25585', '#ea86ac', '#ffc4d6'], ['#4a3024', '#6e4a36', '#97694a', '#c49a70']];
// Every choice of the wardrobe. Position in a list = what the save file keeps, so only add at the end.
const LOOKS = {
  hair: [['bob', 'บ๊อบ'], ['long', 'ผมยาว'], ['twin', 'แกละคู่'], ['short', 'ผมสั้น'], ['pony', 'หางม้า'], ['bun', 'มวยคู่'], ['braid', 'ถักเปีย'], ['wavy', 'ลอนยาว'], ['spiky', 'ผมชี้'], ['side', 'หางข้าง']],
  body: [['กระโปรง ถุงเท้าสั้น'], ['ขาสั้น'], ['ขายาว'], ['ถุงน่องดำ'], ['ถุงน่องขาว'], ['ถุงเท้าสูงเข้ม'], ['ถุงเท้าสูงแดง']],
  hat: [['', 'หมวกประจำอาชีพ'], ['', 'ไม่ใส่'], ['head_cat', 'หูแมว'], ['head_rabbit', 'หูกระต่าย'], ['head_ribbon', 'โบว์'], ['head_flower', 'มงกุฎดอกไม้'], ['head_crown', 'มงกุฎทอง'], ['head_beret', 'เบเรต์'], ['head_straw', 'หมวกฟาง'], ['head_witch', 'หมวกแม่มด'], ['head_phones', 'หูฟัง'], ['head_horns', 'เขาปีศาจ'], ['head_halo', 'วงแหวน'], ['head_sprout', 'ใบไม้']],
  eyes: [['', 'ปกติ'], ['eyes_big', 'ตาโต'], ['eyes_lash', 'ขนตางอน'], ['eyes_happy', 'ตายิ้ม'], ['eyes_cool', 'ตาคม']],
  face: [['', 'ไม่มี'], ['face_blush', 'แก้มแดง'], ['face_freckles', 'กระ'], ['face_glasses', 'แว่น'], ['face_shades', 'แว่นดำ'], ['face_patch', 'ผ้าปิดตา'], ['face_bandage', 'พลาสเตอร์'], ['face_mask', 'หน้ากาก']],
  back: [['', 'ไม่มี'], ['back_cape', 'ผ้าคลุม'], ['back_angel', 'ปีกนางฟ้า'], ['back_fairy', 'ปีกภูต'], ['back_bat', 'ปีกค้างคาว'], ['back_bag', 'เป้'], ['back_fox', 'หางจิ้งจอก'], ['back_cat', 'หางแมว'], ['back_balloon', 'ลูกโป่ง']],
  hairC: [['#33222f', '#443043', '#56404d', '#6a4d5c'], ['#4a2a20', '#6e4028', '#935a34', '#b97a48'], ['#8a5a2c', '#c08a3c', '#e6b75a', '#f9dd8e'], ['#5e1f22', '#94302c', '#c44e38', '#e8805a'],
    ['#6b6c86', '#989ab4', '#c6c9da', '#eef0f7'], ['#8a3560', '#c25585', '#ea86ac', '#ffbdd2'], ['#263a6e', '#3a5ba0', '#5d86cc', '#93b8ec'], ['#1f5c58', '#2f8a7c', '#55b89c', '#97e0c2'], ['#44306e', '#64489c', '#8a6ac4', '#b89be6'], ['#8a4a1c', '#c4742c', '#eda24a', '#ffd286']],
  skinC: [['#cf7f6c', '#eda98f', '#fbd6b4'], ['#d98f86', '#f7bfae', '#ffe7d4'], ['#b06a4a', '#d3926a', '#edbb8e'], ['#8a4c34', '#ad6c48', '#cc9066'], ['#5e3428', '#7d4a36', '#a0684c']],
  eyeC: [['#3a2233'], ['#7a4422'], ['#2468c4'], ['#23803e'], ['#c42c40'], ['#7a3cc4'], ['#c87a10'], ['#0f8a94'], ['#c43c82']],
  scarfC: [['#5e2230', '#86263c', '#a93649', '#c9525c'], ['#23406e', '#2f5c9c', '#4a82c8', '#7cb0e8'], ['#24523a', '#35744a', '#55995c', '#86c27c'], ['#7a4a1c', '#b3742a', '#dda03e', '#f7cc6a'],
    ['#44306e', '#64489c', '#8a6ac4', '#b89be6'], ['#8d8698', '#bdb6c4', '#e2dde4', '#ffffff'], ['#22202e', '#353244', '#4d495e', '#6d687e'], ['#8a3560', '#c25585', '#ea86ac', '#ffbdd2']],
  top: [null, ...DYE], bot: [null, ...DYE], shoe: [null, ...DYE]};
const LOOK0 = {hair: 0, hairC: 0, skinC: 0, eyeC: 0, eyes: 0, face: 0, scarfC: 0, body: 0, top: 0, bot: 0, shoe: 0, hat: 0, back: 0};
const fixLook = l => { const o = {...LOOK0}; for (const k in o) if (l && LOOKS[k][l[k]] !== undefined) o[k] = l[k]; return o; };   // old saves know fewer choices
const hex = h => parseInt(h.slice(1), 16);
const sheetCache = {};
const SOCKS = {3: ['#1f1b2b', '#2f2a40', '#454059'], 4: ['#a9a6c4', '#d8d6e8', '#f4f3fb'], 5: ['#26243a', '#383552', '#524e72'], 6: ['#7a2438', '#a93649', '#d85a62']};
function lookColors(job, L) {                                       // colour in the sheet -> colour to show
  const m = new Map(), J = KIT.jobs[job], set = (k, v) => KIT.base[k].forEach((h, i) => m.set(hex(h), hex(v[Math.min(i, v.length - 1)])));
  const skin = LOOKS.skinC[L.skinC], bot = L.bot ? LOOKS.bot[L.bot].slice(0, 3) : J.skirt, top = LOOKS.top[L.top], s = SOCKS[L.body];
  set('hair', LOOKS.hairC[L.hairC]); set('skin', skin); set('eye', LOOKS.eyeC[L.eyeC]); set('scarf', LOOKS.scarfC[L.scarfC]); set('cream', top || J.cream); set('shirt', J.shirt); set('hem', top && job === 'novice' ? top : J.hem); set('skirt', bot);
  set('thigh', L.body === 1 || L.body === 2 ? bot : L.body === 3 || L.body === 4 ? s : skin); set('calf', L.body === 2 ? bot : s || skin); if (L.body === 2) set('sock', bot); else if (s) set('sock', s); if (L.shoe) set('shoe', LOOKS.shoe[L.shoe]); return m;
}
const lookAcc = (job, L) => [LOOKS.back[L.back][0], LOOKS.eyes[L.eyes][0], LOOKS.face[L.face][0], L.hat ? LOOKS.hat[L.hat][0] : job === 'novice' ? '' : 'head_' + job].filter(Boolean);
async function dress(job, L, sx, sy, w, h) {                       // part of the hero sheet with everything on
  const [body, ...acc] = await Promise.all([`hero/${job}_${LOOKS.hair[L.hair][0]}.png`, ...lookAcc(job, L).map(a => `acc/${a}.png`)].map(loadOnce));
  const c = document.createElement('canvas'), q = c.getContext('2d', {willReadFrequently: true}); w = c.width = w || body.width; h = c.height = h || body.height;
  for (const a of acc) q.drawImage(a, sx, sy, w, h, 0, 0, w, h); q.drawImage(body, sx, sy, w, h, 0, 0, w, h); for (const a of acc) q.drawImage(a, sx, sy + 128, w, h, 0, 0, w, h);
  const d = q.getImageData(0, 0, w, h), a = d.data, map = lookColors(job, L);
  for (let i = 0; i < a.length; i += 4) if (a[i + 3]) { const v = map.get(a[i] << 16 | a[i + 1] << 8 | a[i + 2]); if (v !== undefined) { a[i] = v >> 16; a[i + 1] = v >> 8 & 255; a[i + 2] = v & 255; } }
  q.putImageData(d, 0, 0); return c;
}
async function heroSheet(job, look) {                               // whole sheet: 28 frames x 2 directions
  const L = fixLook(look), key = job + Object.values(L).join(); if (sheetCache[key]) return sheetCache[key];
  const c = await dress(job, L, 0, 0); const ks = Object.keys(sheetCache); if (ks.length > 40) for (const k of ks.slice(0, 20)) delete sheetCache[k]; return sheetCache[key] = c;
}
const imgCache = {}, loadOnce = p => imgCache[p] = imgCache[p] || loadImg(p);
async function loadArt() {
  const names = ['ground', 'arena', 'tufts', 'clouds', 'shade', 'crystal', 'mobs', 'king', 'fx', 'icons', ...Object.keys(MAP.PROP).map(p => 'props/' + p)];
  await Promise.all(names.map(async n => { IMG[n.replace('props/', '')] = await loadImg(n + '.png'); }));
}
// ---- pixel digits
const GL = {0: '699996', 1: '262227', 2: '69124f', 3: 'e1611e', 4: '99f111', 5: 'f8e11e', 6: '68e996', 7: 'f12244', 8: '696996', 9: '699716', '+': '027200', '-': '007000', M: '9ff999', I: '722227', S: '78611e', L: '88888f', V: '999996',
  E: 'f8e88f', U: '999996', P: 'e99e88', G: '78b997', X: '996699', ' ': '000000', '!': '222202'};
function pixText(s, col, k = 1) {
  s = String(s); const c = document.createElement('canvas'); c.width = (s.length * 5 + 2) * k; c.height = 8 * k; const g = c.getContext('2d');
  const each = f => [...s].forEach((ch, i) => { const b = GL[ch] || GL[' ']; for (let y = 0; y < 6; y++) { const r = parseInt(b[y], 16); for (let x = 0; x < 4; x++) if (r & 8 >> x) f(1 + i * 5 + x, 1 + y); } });
  g.fillStyle = '#241927'; each((x, y) => g.fillRect((x - 1) * k, (y - 1) * k, 3 * k, 3 * k)); g.fillStyle = col; each((x, y) => g.fillRect(x * k, y * k, k, k)); return c;
}
