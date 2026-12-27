// First map. World is in game pixels; village square and path shape match art/tools/ground.py.
const MAP = (() => {
  const W = 1792, H = 1088, FOREST = 1040, HOME = {x: 262, y: 566}, BEAR = {x: 204, y: 536};
  const T = 16 * Math.SQRT2;                                        // one tile of the old game, measured on the ground (y counts double)
  const dist = (a, b) => Math.hypot(a.x - b.x, (a.y - b.y) * 2) / T;
  const pathY = x => 560 + 74 * Math.sin((x - 262) / 190), pathX = y => 700 + 60 * Math.sin(y / 120);
  // prop: [anchor x, anchor y, blocking radius px (0 = walk through), shadow half width]
  const PROP = {bush: [18, 28, 12, 15], bush_blue: [18, 28, 12, 15], bush_pink: [18, 28, 12, 15], rock_a: [17, 18, 15, 17], rock_b: [9, 11, 8, 9], sapling: [35, 105, 6, 16], signpost: [13, 69, 5, 8],
    tree_pink: [82, 171, 9, 30], tree_round: [101, 207, 11, 40], tree_tall: [44, 209, 9, 22], stall: [50, 90, 34, 0], street_lamp: [13, 122, 6, 8], barrel: [11, 30, 9, 10], crates: [22, 34, 17, 18],
    crate_apples: [15, 21, 12, 13], sacks: [14, 25, 12, 13], cart: [30, 38, 22, 24], pot_flowers: [16, 36, 8, 9], parasol_table: [40, 78, 18, 26], bench_s: [25, 42, 18, 0], shroom_red: [28, 45, 13, 16], shroom_violet: [24, 38, 11, 14]};
  const scene = [['stall', 160, 524], ['crate_apples', 112, 548], ['barrel', 222, 510], ['sacks', 96, 566], ['street_lamp', 262, 498], ['street_lamp', 392, 606], ['parasol_table', 168, 616], ['pot_flowers', 120, 596],
    ['pot_flowers', 398, 542], ['cart', 336, 512], ['crates', 380, 522], ['bench_s', 300, 634], ['signpost', 452, 590], ['tree_pink', 98, 474], ['tree_pink', 426, 492], ['sapling', 230, 676], ['bush_pink', 350, 660], ['bush', 60, 530]]
    .map(([n, x, y]) => ({n, x, y}));
  let s = 77; const R = () => (s = s * 16807 % 2147483647) / 2147483647;
  const free = (x, y, d) => Math.hypot((x - 262) / 230, (y - 560) / 130) > 1 && Math.abs(y - pathY(x)) > d * .5 + 16 && !(y > 130 && y < H - 110 && Math.abs(x - pathX(y)) < d + 26)
    && scene.every(o => Math.hypot(o.x - x, (o.y - y) * 2) > d + (PROP[o.n][3] || 20));
  const put = (names, n, x0, x1, d) => { for (let i = 0, k = 0; i < n && k < 900; k++) { const x = Math.round(x0 + R() * (x1 - x0)), y = Math.round(70 + R() * (H - 84)); if (free(x, y, d)) { scene.push({n: names[Math.floor(R() * names.length)], x, y}); i++; } } };
  put(['tree_round', 'tree_pink'], 9, 430, FOREST - 60, 120); put(['sapling', 'bush_pink', 'bush_blue', 'bush', 'rock_a', 'rock_b'], 42, 30, FOREST, 44);
  put(['tree_round', 'tree_tall', 'tree_tall'], 11, FOREST + 60, W - 40, 105); put(['shroom_red', 'shroom_violet', 'shroom_violet', 'bush', 'rock_a', 'rock_b'], 46, FOREST + 20, W - 24, 42);
  for (const o of scene) o.r = PROP[o.n][2];
  // packs as in the old game: 3 + 2 per zone, 7-10 monsters and one leader each
  const packs = [['jelly', 560, 380], ['jelly', 520, 800], ['jelly', 850, 690], ['pjelly', 860, 300], ['pjelly', 880, 930], ['mush', 1190, 330], ['mush', 1200, 760], ['mush', 1440, 660], ['bmush', 1560, 260], ['bmush', 1590, 890]].map(([t, x, y], id) => ({id, t, x, y}));
  const zone = x => x < FOREST ? 'ทุ่งปุยฝ้าย · Lv 1–6' : 'ป่าเห็ดพองลม · Lv 7–12';
  const inTown = o => Math.hypot((o.x - 262) / 200, (o.y - 560) / 105) < 1;
  // pushes o out of solid things, keeps it on the map
  function push(o, r = 6) {
    for (const p of scene) if (p.r) { const dx = o.x - p.x, dy = (o.y - p.y) * 2, d = Math.hypot(dx, dy) || 1, m = r + p.r; if (d < m) { o.x += dx / d * (m - d); o.y += dy / d * (m - d) / 2; } }
    o.x = Math.max(14, Math.min(W - 14, o.x)); o.y = Math.max(52, Math.min(H - 8, o.y));
  }
  return {W, H, T, HOME, BEAR, PROP, scene, packs, zone, inTown, dist, push};
})();
if (typeof module !== 'undefined') module.exports = MAP;
