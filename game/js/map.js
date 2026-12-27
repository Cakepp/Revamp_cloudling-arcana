// Maps. World is in game pixels; cliffs, ponds, square and paths match art/tools/ground.py. MAP.use('field' | 'arena') switches.
const MAP = (() => {
  const W = 1792, H = 1088, FOREST = 1040, HOME = {x: 262, y: 566};
  const T = 16 * Math.SQRT2;                                        // one tile of the old game, measured on the ground (y counts double)
  const dist = (a, b) => Math.hypot(a.x - b.x, (a.y - b.y) * 2) / T;
  const pathY = x => 560 + 74 * Math.sin((x - 262) / 190), pathX = y => 700 + 60 * Math.sin(y / 120);
  // prop: [anchor x, anchor y, blocking radius px (0 = walk through), half width kept free, extra blocking circles [dx, dy, r]]
  const PROP = {bush: [18, 28, 12, 15], bush_blue: [18, 28, 12, 15], bush_pink: [18, 28, 12, 15], rock_a: [17, 18, 15, 17], rock_b: [9, 11, 8, 9], sapling: [35, 105, 6, 16], signpost: [13, 69, 5, 8],
    tree_pink: [82, 171, 9, 30], tree_round: [101, 207, 11, 40], tree_tall: [44, 209, 9, 22], stall: [50, 90, 34, 0], street_lamp: [13, 122, 6, 8], barrel: [11, 30, 9, 10], crates: [22, 34, 17, 18],
    crate_apples: [15, 21, 12, 13], sacks: [14, 25, 12, 13], cart: [30, 38, 22, 24], pot_flowers: [16, 36, 8, 9], parasol_table: [40, 78, 18, 26], bench_s: [25, 42, 18, 0], shroom_red: [28, 45, 13, 16], shroom_violet: [24, 38, 11, 14],
    hill_a: [53, 61, 54, 60], hill_b: [31, 38, 32, 38], hill_c: [47, 62, 48, 54], hill_d: [29, 39, 30, 36], house_red: [59, 97, 0, 50, [[-20, -13, 30], [20, -13, 30]]], house_blue: [53, 97, 0, 46, [[-17, -12, 28], [17, -12, 28]]], house_plum: [49, 97, 0, 42, [[-15, -11, 26], [15, -11, 26]]],
    board: [25, 49, 0, 26, [[-14, -2, 8], [0, -2, 8], [14, -2, 8]]], gate: [31, 87, 0, 30, [[-25, -2, 8], [25, -2, 8], [0, -8, 14]]]};
  const FLAT = new Set(['stall', 'house_red', 'house_blue', 'house_plum', 'hill_a', 'hill_b', 'hill_c', 'hill_d']);
  const at = L => L.map(([n, x, y]) => ({n, x, y}));
  let s = 77; const R = () => (s = s * 16807 % 2147483647) / 2147483647;
  const inWood = x => x > FOREST;

  // ---- field: village, cotton meadow, mushroom forest
  const field = (() => {
    const ponds = [{x: 330, y: 250, r: 78}, {x: 1350, y: 905, r: 70}];
    const scene = at([['house_red', 122, 458], ['house_blue', 258, 438], ['house_plum', 398, 456], ['stall', 160, 524], ['crate_apples', 112, 548], ['barrel', 222, 510], ['sacks', 96, 566], ['street_lamp', 330, 486], ['street_lamp', 428, 602], ['parasol_table', 168, 616], ['pot_flowers', 120, 596],
      ['pot_flowers', 398, 506], ['cart', 58, 616], ['crates', 440, 548], ['bench_s', 246, 640], ['signpost', 452, 590], ['tree_pink', 40, 480], ['tree_pink', 486, 476], ['sapling', 222, 690], ['bush_pink', 350, 684], ['bush', 46, 540], ['board', 312, 508], ['gate', 112, 676], ['bush_blue', 56, 700],
      ['hill_a', 486, 214], ['hill_b', 548, 246], ['hill_a', 930, 424], ['hill_b', 996, 452], ['hill_a', 300, 878], ['hill_b', 372, 906], ['hill_b', 690, 1000], ['hill_c', 1320, 404], ['hill_d', 1384, 428], ['hill_c', 1420, 214], ['hill_c', 1700, 500], ['hill_d', 1640, 526], ['hill_d', 1080, 930], ['hill_c', 1060, 180]]);
    const free = (x, y, d) => Math.hypot((x - 262) / 236, (y - 550) / 150) > 1 && Math.abs(y - pathY(x)) > d * .5 + 16 && !(y > 130 && y < H - 110 && Math.abs(x - pathX(y)) < d + 26)
      && ponds.every(o => Math.hypot(o.x - x, (o.y - y) * 2) > d + o.r) && scene.every(o => Math.hypot(o.x - x, (o.y - y) * 2) > d + (PROP[o.n][3] || 20));
    const put = (names, n, x0, x1, d) => { for (let i = 0, k = 0; i < n && k < 900; k++) { const x = Math.round(x0 + R() * (x1 - x0)), y = Math.round(118 + R() * (H - 176)); if (free(x, y, d)) { scene.push({n: names[Math.floor(R() * names.length)], x, y}); i++; } } };
    put(['tree_round', 'tree_pink'], 8, 430, FOREST - 60, 110); put(['sapling', 'bush_pink', 'bush_blue', 'bush', 'rock_a', 'rock_b'], 36, 30, FOREST, 44);
    put(['tree_round', 'tree_tall', 'tree_tall'], 11, FOREST + 60, W - 40, 95); put(['shroom_red', 'shroom_violet', 'shroom_violet', 'bush', 'rock_a', 'rock_b'], 42, FOREST + 20, W - 24, 42);
    for (let x = 20; x < W; x += 46 + R() * 70) scene.push({n: inWood(x) ? ['shroom_violet', 'bush', 'shroom_red'][Math.floor(R() * 3)] : ['bush', 'bush_pink', 'bush_blue'][Math.floor(R() * 3)], x: Math.round(x), y: Math.round(12 + R() * 8), far: 1});   // on top of the back cliff
    const tuft = []; for (let i = 0, k = 0; i < 300 && k < 3000; k++) { const x = Math.round(16 + R() * (W - 32)), y = Math.round(104 + R() * (H - 150)); if (free(x, y, 2)) { tuft.push({tuft: (inWood(x + (R() - .5) * 90) ? 2 : 0) + (R() < .3 ? 1 : 0), x, y, p: R() * 6}); i++; } }
    // packs as in the old game: 3 + 2 per zone, 7-10 monsters and one leader each
    const packs = [['jelly', 560, 380], ['jelly', 520, 800], ['jelly', 850, 690], ['pjelly', 860, 300], ['pjelly', 880, 930], ['mush', 1190, 330], ['mush', 1200, 760], ['mush', 1440, 660], ['bmush', 1560, 260], ['bmush', 1590, 890]].map(([t, x, y], id) => ({id, t, x, y}));
    const L = (o = {}) => ({hair: 0, hairC: 0, skinC: 0, eyeC: 0, eyes: 0, face: 0, scarfC: 0, body: 0, top: 0, bot: 0, shoe: 0, hat: 1, back: 0, ...o});
    const npcs = [
      {id: 'bear', n: 'คุณหมี', act: 'เปิดร้าน', x: 204, y: 536, bear: 1},
      {id: 'board', n: 'พี่กระดาน', act: 'ดูเควสต์', x: 352, y: 516, left: true, job: 'novice', look: L({hair: 4, hairC: 1, skinC: 2, scarfC: 3, top: 6, bot: 2, body: 2, face: 3, back: 5})},
      {id: 'tailor', n: 'ช่างเย็บปุย', act: 'แต่งตัว', x: 306, y: 622, job: 'novice', look: L({hair: 7, hairC: 5, skinC: 1, eyeC: 8, eyes: 2, scarfC: 5, top: 10, bot: 9, body: 4, hat: 4})},
      {id: 'master', n: 'ปรมาจารย์อาชีพ', act: 'คุยเรื่องอาชีพ', x: 384, y: 548, left: true, job: 'summoner', look: L({hair: 1, hairC: 4, eyeC: 5, scarfC: 4, hat: 9, back: 1, body: 2})},
      {id: 'gate', n: 'ผู้เฝ้าประตูม่วง', act: 'เข้าประตู', x: 150, y: 668, job: 'rogue', look: L({hair: 8, hairC: 8, eyeC: 5, skinC: 3, scarfC: 6, body: 2, eyes: 4})}];
    const waters = ponds.map(o => ({x: o.x, y: o.y, r: o.r - 6}));
    return {id: 'field', img: 'ground', W, H, VH: H + 130, HOME, scene, packs, npcs, tuft, ponds, waters, sky: true, wood: FOREST, y0: 100, y1: H - 46};
  })();

  // ---- arena behind the purple gate
  const arena = (() => {
    const w = 800, h = 600, cx = 400, cy = 320, rx = 300, scene = at([['shroom_red', 150, 190], ['shroom_violet', 640, 176], ['shroom_red', 676, 460], ['shroom_violet', 124, 440], ['hill_c', 70, 300], ['hill_d', 742, 330], ['rock_a', 520, 156], ['rock_b', 268, 160], ['shroom_violet', 330, 150], ['shroom_red', 420, 148]]);
    for (let i = 0; i < 26; i++) { const a = i / 26 * 6.283, k = 1.24 + R() * .18, x = Math.round(cx + Math.cos(a) * rx * k), y = Math.round(cy + Math.sin(a) * rx / 2 * k); if (x > 20 && x < w - 20 && scene.every(o => Math.hypot(o.x - x, (o.y - y) * 2) > 56)) scene.push({n: Math.sin(a) > .35 ? ['shroom_violet', 'bush', 'shroom_red'][i % 3] : 'tree_tall', x, y}); }
    const tuft = []; for (let i = 0; i < 70; i++) { const a = R() * 6.283, k = 1.02 + R() * .3; tuft.push({tuft: 2 + (i % 3 === 0 ? 1 : 0), x: Math.round(cx + Math.cos(a) * rx * k), y: Math.round(cy + Math.sin(a) * rx / 2 * k), p: R() * 6}); }
    return {id: 'arena', img: 'arena', W: w, H: h, VH: h, HOME: {x: cx, y: cy + 80}, scene, packs: [], npcs: [], tuft, ponds: [], waters: [], wood: 0, y0: 40, y1: h - 20, ring: {x: cx, y: cy, r: rx}};
  })();
  for (const m of [field, arena]) { m.solid = [...m.ponds]; for (const o of m.scene) { o.r = PROP[o.n][2]; if (o.r) m.solid.push(o); for (const [a, b, r] of PROP[o.n][4] || []) m.solid.push({x: o.x + a, y: o.y + b, r}); } }

  const M = {T, PROP, FLAT, dist, maps: {field, arena}, BEAR: field.npcs[0], use(k) { Object.assign(M, {ring: null, sky: false}, M.maps[k]); },
    zone: x => M.id === 'arena' ? 'วังราชาเห็ดพองลม' : x < FOREST ? 'ทุ่งปุยฝ้าย · Lv 1–6' : 'ป่าเห็ดพองลม · Lv 7–12', inTown: o => M.id === 'field' && Math.hypot((o.x - 262) / 200, (o.y - 560) / 105) < 1,
    push(o, r = 6) {                                                // pushes o out of solid things, keeps it on the map
      for (const p of M.solid) { const dx = o.x - p.x; if (dx > 90 || dx < -90) continue; const dy = (o.y - p.y) * 2, d = Math.hypot(dx, dy) || 1, m = r + p.r; if (d < m) { o.x += dx / d * (m - d); o.y += dy / d * (m - d) / 2; } }
      if (M.ring) { const q = M.ring, dx = o.x - q.x, dy = (o.y - q.y) * 2, d = Math.hypot(dx, dy); if (d > q.r) { o.x = q.x + dx / d * q.r; o.y = q.y + dy / d * q.r / 2; } }
      o.x = Math.max(14, Math.min(M.W - 14, o.x)); o.y = Math.max(M.y0, Math.min(M.y1, o.y));
    }};
  M.use('field'); return M;
})();
if (typeof module !== 'undefined') module.exports = MAP;
