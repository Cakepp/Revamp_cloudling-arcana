// Picture loading and exact-colour recolouring. ART (made by tools/pack.js) holds data URIs in the one-file build.
const ART_SRC = p => (typeof ART !== 'undefined' && ART[p]) || 'assets/' + p;
const IMG = {};
const loadImg = p => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('โหลดภาพไม่ได้: ' + p)); i.src = ART_SRC(p); });
const LOOKS = {
  hair: [['bob', 'บ๊อบ'], ['long', 'ผมยาว'], ['twin', 'แกละคู่'], ['short', 'ผมสั้น']], body: [['กระโปรง'], ['ขาสั้น']],
  base: {hair: ['#33222f', '#443043', '#56404d', '#6a4d5c'], skin: ['#cf7f6c', '#eda98f', '#fbd6b4'], scarf: ['#5e2230', '#86263c', '#a93649', '#c9525c']},
  hairC: [['#33222f', '#443043', '#56404d', '#6a4d5c'], ['#4a2a20', '#6e4028', '#935a34', '#b97a48'], ['#8a5a2c', '#c08a3c', '#e6b75a', '#f9dd8e'], ['#5e1f22', '#94302c', '#c44e38', '#e8805a'],
    ['#6b6c86', '#989ab4', '#c6c9da', '#eef0f7'], ['#8a3560', '#c25585', '#ea86ac', '#ffbdd2'], ['#263a6e', '#3a5ba0', '#5d86cc', '#93b8ec'], ['#1f5c58', '#2f8a7c', '#55b89c', '#97e0c2']],
  skinC: [['#cf7f6c', '#eda98f', '#fbd6b4'], ['#d98f86', '#f7bfae', '#ffe7d4'], ['#b06a4a', '#d3926a', '#edbb8e'], ['#8a4c34', '#ad6c48', '#cc9066'], ['#5e3428', '#7d4a36', '#a0684c']],
  scarfC: [['#5e2230', '#86263c', '#a93649', '#c9525c'], ['#23406e', '#2f5c9c', '#4a82c8', '#7cb0e8'], ['#24523a', '#35744a', '#55995c', '#86c27c'], ['#7a4a1c', '#b3742a', '#dda03e', '#f7cc6a'],
    ['#44306e', '#64489c', '#8a6ac4', '#b89be6'], ['#8d8698', '#bdb6c4', '#e2dde4', '#ffffff'], ['#22202e', '#353244', '#4d495e', '#6d687e'], ['#8a3560', '#c25585', '#ea86ac', '#ffbdd2']]};
const hex = h => parseInt(h.slice(1), 16);
const sheetCache = {};
async function heroSheet(job, look) {
  const path = `hero/${job}_${LOOKS.hair[look.hair][0]}_${look.body}.png`, key = [path, look.hairC, look.skinC, look.scarfC].join();
  if (sheetCache[key]) return sheetCache[key];
  const im = await loadImg(path), c = document.createElement('canvas'); c.width = im.width; c.height = im.height;
  const g = c.getContext('2d', {willReadFrequently: true}); g.drawImage(im, 0, 0);
  const d = g.getImageData(0, 0, c.width, c.height), a = d.data, map = new Map();
  for (const k of ['hair', 'skin', 'scarf']) LOOKS.base[k].forEach((h, i) => map.set(hex(h), hex(LOOKS[k + 'C'][look[k + 'C']][i])));
  for (let i = 0; i < a.length; i += 4) if (a[i + 3]) { const v = map.get(a[i] << 16 | a[i + 1] << 8 | a[i + 2]); if (v !== undefined) { a[i] = v >> 16; a[i + 1] = v >> 8 & 255; a[i + 2] = v & 255; } }
  g.putImageData(d, 0, 0); return sheetCache[key] = c;
}
async function loadArt() {
  const names = ['ground', 'mobs', 'fx', 'icons', ...Object.keys(MAP.PROP).map(p => 'props/' + p)];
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
