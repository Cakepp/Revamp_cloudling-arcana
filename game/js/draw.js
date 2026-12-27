// Drawing. The canvas has one dot per game pixel and is scaled by a whole number, so every pixel stays square and sharp.
const cv = document.getElementById('c'), g = cv.getContext('2d');
const shc = document.createElement('canvas'), sg = shc.getContext('2d');   // shadow layer
const V = {n: 4, dpr: 1, w: 1, h: 1, L: 0, T: 0};
function fit() {                                                    // camera: about 20% farther than the old game (Cake, 27 Dec: "a bit farther than this")
  V.dpr = window.devicePixelRatio || 1; const wide = innerWidth >= 900 ? .7 : 0; V.n = Math.max(1, Math.round((1.67 + wide) * V.dpr));
  V.w = Math.ceil(innerWidth * V.dpr / V.n); V.h = Math.ceil(innerHeight * V.dpr / V.n); cv.width = V.w; cv.height = V.h; shc.width = V.w; shc.height = V.h; cv.style.width = V.w * V.n / V.dpr + 'px'; cv.style.height = V.h * V.n / V.dpr + 'px';
}
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
function disc(x, y, rx, c) { g.fillStyle = c; x = Math.round(x); y = Math.round(y); const ry = Math.max(1, Math.round(rx * .46)); for (let j = -ry; j <= ry; j++) { const w = Math.round(rx * Math.sqrt(1 - (j / (ry + .6)) ** 2)); g.fillRect(x - w, y + j, w * 2, 1); } }
function oval(cx, cy, rx, c, th = 1) {                              // 1px ground ring, twice as wide as tall
  g.fillStyle = c; const n = Math.ceil(rx * 5.2); let a = 0, b = 0;
  for (let i = 0; i < n; i++) { const q = i / n * 6.2832, x = Math.round(cx + Math.cos(q) * rx), y = Math.round(cy + Math.sin(q) * rx / 2); if (x !== a || y !== b) { g.fillRect(x, y, th, th); a = x; b = y; } }
}
function ring1(cx, cy, r, c) { g.fillStyle = c; let x = r, y = 0, e = 1 - r; while (x >= y) { for (const [a, b] of [[x, y], [y, x], [-x, y], [-y, x], [x, -y], [y, -x], [-x, -y], [-y, -x]]) g.fillRect(Math.round(cx + a), Math.round(cy + b), 1, 1); y++; if (e < 0) e += 2 * y + 1; else { x--; e += 2 * (y - x) + 1; } } }
function line(x, y, x2, y2, c, th = 1) { const n = Math.max(1, Math.round(Math.max(Math.abs(x2 - x), Math.abs(y2 - y)))); g.fillStyle = c; for (let i = 0; i <= n; i++) g.fillRect(Math.round(x + (x2 - x) * i / n), Math.round(y + (y2 - y) * i / n), th, th); }
const spark = (x, y, r, a, b) => { x = Math.round(x); y = Math.round(y); g.fillStyle = b; g.fillRect(x - r, y, r * 2 + 1, 1); g.fillRect(x, y - r, 1, r * 2 + 1); const q = Math.max(1, r - 2); g.fillRect(x - q, y - q, q * 2 + 1, q * 2 + 1); g.fillStyle = a; g.fillRect(x - 1, y, 3, 1); g.fillRect(x, y - 1, 1, 3); };
const FXR = ['hit', 'fire', 'ice', 'bolt', 'holy', 'puff', 'heal', 'level', 'slash', 'arrow', 'summon'];
const flash = document.createElement('canvas'), fg = flash.getContext('2d'); flash.width = flash.height = 64;
function sprite(im, sx, sy, x, y, left, white) {                    // 64x64 cell with its foot at (32, 57) or (32, 53); the king has 128x128 cells
  if (im === IMG.king) { const q = white ? .55 : 1; g.save(); g.translate(x, y); if (left) g.scale(-1, 1); if (white) g.globalAlpha = q; g.drawImage(im, sx, 0, 128, 128, -64, -117, 128, 128); g.restore(); return; }
  const fy = im === IMG.mobs ? 57 : 53; let src = im, ax = sx, ay = sy;
  if (white) { fg.globalCompositeOperation = 'copy'; fg.drawImage(im, sx, sy, 64, 64, 0, 0, 64, 64); fg.globalCompositeOperation = 'source-atop'; fg.fillStyle = 'rgba(255,255,255,.75)'; fg.fillRect(0, 0, 64, 64); src = flash; ax = ay = 0; }
  if (left) { g.save(); g.translate(x, y); g.scale(-1, 1); g.drawImage(src, ax, ay, 64, 64, -32, -fy, 64, 64); g.restore(); } else g.drawImage(src, ax, ay, 64, 64, x - 32, y - fy, 64, 64);
}
function heroFrame(P) {                                             // the hero or a companion
  if (P.dead) return P.dieT < .2 ? 25 : P.dieT < .5 ? 26 : 27; const a = P.act;
  if (a && !(P.moving && a.k === 'hurt')) {   // never slide in the hurt pose while walking away
    const k = Math.min(1, a.t / a.l); return a.k === 'atk' ? 11 + Math.min(5, Math.floor(k * 6)) : a.k === 'cast' ? 17 + Math.min(5, Math.floor(k * 6)) : 23 + (k > .5 ? 1 : 0); }
  if (P.moving) return Math.floor(P.step); return P.idle % 3.4 > 3.25 ? 9 : P.idle % 1.4 > .7 ? 8 : 10;
}
function mobFrame(m) {
  if (m.dead) return 17 + Math.floor(m.die / .09); if (m.fl > .04) return 16; if (m.busy > 0) { return m.busy > .3 ? 9 : 11 + Math.floor((.3 - m.busy) / .3 * 4); }
  if (m.lunge > 0) return 9 + Math.floor((1 - m.lunge / .36) * 6); return m.moving ? 8 + Math.floor(m.hop) % 8 : Math.floor(m.ph) % 8;
}
// ---- light comes from the upper left front, so every shadow lies on the ground to the right and a little up
const SHX = .5, SHY = .24;
function layShadow(im, sx, sy, w, h, ax, ay, X, Y, left, k = 1) {         // silhouette of a picture laid on the ground; (ax, ay) = foot
  const m = left ? -1 : 1, a = SHX * k, c = SHY * k; sg.setTransform(m, 0, -a, c, X - m * ax + a * ay, Y - c * ay); sg.drawImage(im, sx, sy, w, h, 0, 0, w, h);
}
function shadows(all, L, TP) {
  sg.setTransform(1, 0, 0, 1, 0, 0); sg.globalCompositeOperation = 'source-over'; sg.clearRect(0, 0, V.w, V.h); sg.imageSmoothingEnabled = false;
  for (const o of all) {
    const X = Math.round(o.x) - L, Y = Math.round(o.y) - TP - 1;
    if (o.tuft !== undefined || o.k || o.far) continue;
    if (o === P || o.ally || o.npc) { if (o.bear) layShadow(IMG.mobs, 0, 576, 64, 64, 32, 57, X, Y, false); else if (o.sheet) layShadow(o.sheet, (o.npc ? 10 : heroFrame(o)) * 64, (o.dir || 0) * 64, 64, 64, 32, 53, X, Y, o.left); }
    else if (o.d) { if (!o.dead) { if (o.boss) layShadow(IMG.king, mobFrame(o) * 128, 0, 128, 128, 64, 117, X, Y, o.left); else layShadow(IMG.mobs, mobFrame(o) * 64, o.row * 64, 64, 64, 32, 57, X, Y, o.left); } }
    else if (o.sum) layShadow(IMG.mobs, 0, 512, 64, 64, 32, 57, X, Y - 4, o.left);
    else if (o.crystal) layShadow(IMG.crystal, 0, 0, 40, 64, 20, 60, X, Y);
    else { const im = IMG[o.n], q = MAP.PROP[o.n]; layShadow(im, 0, 0, im.width, im.height, q[0], q[1], X, Y, false, MAP.FLAT.has(o.n) ? .8 : 1); }
  }
  sg.setTransform(1, 0, 0, 1, 0, 0); sg.globalCompositeOperation = 'source-in'; sg.fillStyle = MAP.id === 'arena' ? '#170f2c' : '#1d2f3c'; sg.fillRect(0, 0, V.w, V.h); g.globalAlpha = .32; g.drawImage(shc, 0, 0); g.globalAlpha = 1;
}
function water(L, TP) {                                             // glints that slide on the ponds
  for (const q of MAP.waters) { if (q.x < L - 90 || q.x > L + V.w + 90) continue; for (let i = 0; i < 22; i++) { const a = i * 2.4, d = .25 + (i * .37 % 1) * .6, u = (G.t * .35 + i * .43) % 1.6; if (u > 1) continue; const w = Math.round(2 + Math.sin(u * 3.14) * 6), x = Math.round(q.x + Math.cos(a) * q.r * d + u * 5) - L, y = Math.round(q.y + 3 + Math.sin(a) * q.r * .5 * d) - TP; g.fillStyle = i % 3 ? '#93d6ee' : '#d6f4fb'; g.fillRect(x - w, y, w * 2, 1); if (i % 3 === 0) g.fillRect(x - w + 3, y + 1, w, 1); } }
}
function sky(L, TP) {                                               // seen past the front edge of the island; far clouds move slower
  const y0 = MAP.H - 60 - TP; if (y0 > V.h) return; const h = V.h - y0, C = ['#5f8ad2', '#6f97dd', '#86ade8', '#a3c4f0']; C.forEach((c, i) => { g.fillStyle = c; g.fillRect(0, y0 + Math.round(h * i / 4), V.w, Math.ceil(h / 4) + 1); });
  const im = IMG.clouds; for (const [sy, sh, k, v] of [[0, 46, .35, 2], [46, 44, .55, 4], [90, 60, .8, 7]]) { let x = -Math.round((L * k + G.t * v) % 512); const y = Math.round(MAP.VH - 104 - TP + sy * .62 + (TP - (MAP.VH - V.h)) * (k - 1) * .5); for (; x < V.w; x += 512) g.drawImage(im, 0, sy, 512, sh, x, y, 512, sh); }
}
function air(L, TP) {                                               // over everything: cloud shade, forest beams, drifting specks
  if (MAP.sky) { g.globalAlpha = .1; const ox = Math.round((L + G.t * 9) % 384), oy = Math.round((TP + G.t * 3) % 192); for (let x = -ox; x < V.w; x += 384) for (let y = -oy; y < V.h; y += 192) g.drawImage(IMG.shade, x, y); g.globalAlpha = 1; }
  const wx = MAP.wood; for (let i = 0; i < 9; i++) { const x0 = (wx || 40) + 30 + i * 86, x = Math.round(x0 - L * 1.06 + wx * .06); if (x < -160 || x > V.w + 60) continue; const w = 16 + i * 7 % 18; g.globalAlpha = .05 + .035 * Math.sin(G.t * .5 + i * 1.7); g.fillStyle = '#fff6c8'; for (let y = 0; y < V.h; y += 2) { const k = Math.round(x + y * .42); g.fillRect(k, y, w, 2); if (w > 22) g.fillRect(k + 7, y, w - 16, 2); } } g.globalAlpha = 1;
  for (let i = 0; i < 26; i++) { const wood = L + V.w / 2 > (wx || -1), sp = 5 + i % 4 * 3, W = V.w + 40, H = V.h + 30, x = ((i * 97.3 + G.t * sp - L * .9) % W + W) % W - 20, y = ((i * 61.7 + Math.sin(G.t * .7 + i) * 9 - (wood ? G.t * 4 : -G.t * 6) - TP * .9) % H + H) % H - 15, on = Math.sin(G.t * 2.2 + i * 2.1); if (on < -.2) continue; g.fillStyle = wood ? (on > .6 ? '#f2ffb0' : '#a9e87c') : i % 3 ? '#fff6e6' : '#ffd2dc'; g.fillRect(Math.round(x), Math.round(y), on > .5 ? 2 : 1, wood && on > .5 ? 2 : 1); }
}
function drawNpc(o, x, y) {
  if (o.bear) sprite(IMG.mobs, Math.floor(G.t * 2.4) % 4 * 64, 9 * 64, x, y); else if (o.sheet) { const q = (G.t + o.x) % 3.4; sprite(o.sheet, (q > 3.25 ? 9 : q % 1.4 > .7 ? 8 : 10) * 64, 0, x, y, o.left); }
  const m = QUEST.mark(o.id); if (m) { const b = Math.round(Math.sin(G.t * 3) * 2), Y = y - 66 + b; g.drawImage(pixMark(m), x - 6, Y); }
}
const marks = {}, pixMark = m => marks[m] = marks[m] || pixText(m, '#ffd76a', 2);
function drawHero(o, x, y) {
  const up = o.jump ? Math.round(Math.sin(o.jump.t / o.jump.l * 3.14) * 16) : 0, hid = o === P && P.buffs.some(b => b.k === 'g_hide'); if (hid) g.globalAlpha = .5; sprite(o.sheet, heroFrame(o) * 64, o.dir * 64, x, y - up, o.left, o.fl > .06); g.globalAlpha = 1;
}
function hpBar(x, y, w, k, c = '#e0605e', c2 = '#ff9d8c') { const n = Math.max(1, Math.round(w * k)); g.fillStyle = '#241927'; g.fillRect(x - w / 2 - 1, y - 1, w + 2, 5); g.fillStyle = '#5a3346'; g.fillRect(x - w / 2, y, w, 3); g.fillStyle = c; g.fillRect(x - w / 2, y, n, 3); g.fillStyle = c2; g.fillRect(x - w / 2, y, n, 1); }
function draw() {
  if (!G.cam) G.cam = {x: P.x, y: P.y}; const sh = G.shake > 0 ? Math.round(Math.sin(G.t * 70) * 2) : 0, lim = (c, v, w) => v >= w ? Math.round((w - v) / 2) : Math.round(clamp(c - v / 2, 0, w - v));
  V.L = lim(G.cam.x, V.w, MAP.W) + sh; V.T = lim(G.cam.y - 14, V.h, MAP.VH); const {L, T: TP} = V;
  g.imageSmoothingEnabled = false; g.fillStyle = MAP.id === 'arena' ? '#2c5a4a' : '#5f8ad2'; g.fillRect(0, 0, V.w, V.h); if (MAP.sky) sky(L, TP); g.drawImage(IMG[MAP.img], -L, -TP); water(L, TP);
  const vis = o => o.x > L - 150 && o.x < L + V.w + 110 && o.y > TP - 40 && o.y < TP + V.h + 215;
  const all = []; for (const o of MAP.scene) if (vis(o)) all.push(o); for (const o of MAP.tuft) if (o.x > L - 10 && o.x < L + V.w + 10 && o.y > TP && o.y < TP + V.h + 14) all.push(o);
  for (const m of G.mobs) if ((!m.dead || m.die < .45) && vis(m)) all.push(m);
  for (const s of G.sums) all.push(s); for (const s of G.allies) all.push(s); if (G.crystal && !G.crystal.dead) all.push(G.crystal); for (const o of MAP.npcs) if (vis(o)) { o.npc = 1; all.push(o); }
  for (const d of G.drops) if (vis(d)) all.push(d); all.push(P); shadows(all, L, TP);
  const FOOT = 'rgba(29,47,60,.3)'; for (const o of all) { const w = o === P || o.ally ? (o.dead ? 13 : 8) : o.npc ? (o.bear ? 13 : 8) : o.d ? (o.dead ? 0 : (o.hop > 2 && o.hop < 7 ? 8 : 11) * (o.boss ? 2.5 : o.sc)) : o.n && !MAP.FLAT.has(o.n) && !o.far ? Math.min(14, MAP.PROP[o.n][2]) : 0; if (w) disc(o.x - L, o.y - TP - 1, w, FOOT); }
  for (const q of G.tele) { const r = q.r * T; disc(q.x - L, q.y - TP, r, 'rgba(214,52,72,.24)'); disc(q.x - L, q.y - TP, r * q.t / q.w, 'rgba(214,52,72,.3)'); oval(q.x - L, q.y - TP, r, '#ff8a80'); }
  if (P.tg && !P.tg.dead) { const m = P.tg, w = m.boss ? 44 : 17 * m.sc; oval(m.x - L, m.y - TP - 1, w, '#ffd76a'); oval(m.x - L, m.y - TP - 1, w + 1, '#a93649'); }
  if (P.goal && !P.goal.f) oval(P.goal.x - L, P.goal.y - TP, 5, '#fff3da');
  for (const f of G.fx) if (f.k === 'ring') { const k = Math.min(1, f.t / f.l * 1.4); oval(f.x - L, f.y - TP, f.r * k, f.c, 2); oval(f.x - L, f.y - TP, f.r * k * .86, f.c); }
  all.sort((a, b) => a.y - b.y);
  for (const o of all) {
    const x = Math.round(o.x) - L, y = Math.round(o.y) - TP;
    if (o.tuft !== undefined) { const near = !P.dead && Math.abs(P.x - o.x) < 10 && Math.abs(P.y - o.y) < 6, f = near ? (P.x < o.x ? 2 : 0) : Math.round(1 + Math.sin(G.t * 1.6 + o.p + o.x * .012) * .9); g.drawImage(IMG.tufts, f * 16, o.tuft * 14, 16, 14, x - 8, y - 13, 16, 14);
    } else if (o.npc) drawNpc(o, x, y); else if (o === P || o.ally) { drawHero(o, x, y); if (o.ally && !o.dead) hpBar(x, y - 52, 20, o.hp / o.mhp, '#5fb864', '#a8e88a');
    } else if (o.crystal) { g.drawImage(IMG.crystal, Math.floor(G.t * 4) % 3 * 40, 0, 40, 64, x - 20, y - 60, 40, 64); hpBar(x, y - 68, 34, o.hp / o.mhp, '#8d68e0', '#d2b8ff');
    } else if (o.d) {                                              // monster
      const k = o.lunge > 0 ? Math.sin((1 - o.lunge / .36) * 3.14) * .45 : 0, mx = x + Math.round((o.lx || 0) * k), my = y + Math.round((o.ly || 0) * k); o.boss ? sprite(IMG.king, mobFrame(o) * 128, 0, mx, my, o.left, !o.dead && o.fl > .1) : sprite(IMG.mobs, mobFrame(o) * 64, o.row * 64, mx, my, o.left, !o.dead && o.fl > .1);
      if (o.slow > 0 && !o.dead) { g.fillStyle = '#d2f4ff'; for (let i = 0; i < 3; i++) g.fillRect(x - 8 + i * 8, y - 6 - Math.floor(G.t * 9 + i * 5) % 16, 2, 2); }
      if (!o.dead && !o.boss && (o.hp < o.mhp || o === P.tg)) hpBar(x, y - (o.leader ? 58 : 44), o.leader ? 34 : 22, o.hp / o.mhp);
    } else if (o.sum) sprite(IMG.mobs, Math.floor(o.ph) % 4 * 64, 8 * 64, x, y - Math.round(Math.sin(o.ph * .6) * 2), o.left, o.fl > 0);
    else if (o.k) { const b = Math.round(Math.abs(Math.sin(Math.min(o.t, .5) * 6.28)) * 9); if (o.k === 'gear') { g.fillStyle = '#4a2a18'; g.fillRect(x - 7, y - 11 - b, 14, 12); g.fillStyle = '#c87b4d'; g.fillRect(x - 6, y - 10 - b, 12, 10); g.fillStyle = '#e8a870'; g.fillRect(x - 6, y - 10 - b, 12, 3); g.fillStyle = '#ffd76a'; g.fillRect(x - 1, y - 10 - b, 3, 10); spark(x + 6, y - 14 - b, 1 + Math.floor(G.t * 4) % 2, '#ffffff', '#ffe99a'); } else if (o.k === 'gold') { g.fillStyle = '#4a2a18'; g.fillRect(x - 4, y - 7 - b, 8, 7); g.fillRect(x - 3, y - 8 - b, 6, 9); g.fillStyle = '#ffd76a'; g.fillRect(x - 3, y - 7 - b, 6, 7); g.fillStyle = '#fff2b4'; g.fillRect(x - 2, y - 6 - b, 2, 3); g.fillStyle = '#dea448'; g.fillRect(x + 1, y - 4 - b, 1, 3); } else g.drawImage(IMG.icons, 20 * 28 + 6, 3, 16, 23, x - 8, y - 22 - b, 16, 23); }
    else {
      const im = IMG[o.n], [ax, ay] = MAP.PROP[o.n], X = x - ax, Y = y - ay, hide = im.height > 38 && !o.far && P.y < o.y && Math.abs(P.x - (o.x - ax + im.width / 2)) < im.width / 2 && P.y - 20 > o.y - ay - 10; o.a = (o.a ?? 1) + ((hide ? .45 : 1) - (o.a ?? 1)) * .15; g.globalAlpha = o.a > .97 ? 1 : o.a; g.drawImage(im, X, Y); g.globalAlpha = 1;
    }
  }
  air(L, TP);
  for (const s of G.shots) { const x = s.x - L, y = s.y - TP - s.z; if (s.kind === 'arrow') { const c = Math.cos(s.a), q = Math.sin(s.a); line(x - c * 7, y - q * 7, x + c * 5, y + q * 5, '#241927', 3); line(x - c * 6, y - q * 6 + 1, x + c * 3, y + q * 3 + 1, '#dea878'); spark(x + c * 6, y + q * 6 + 1, 1, '#ffffff', '#ced9e2'); } else { const big = s.kind === 'big'; for (let i = 3; i > 0; i--) spark(x - Math.cos(s.a) * i * 5, y - Math.sin(s.a) * i * 5, big ? 4 - i : 3 - i, '#ffd2dc', big ? '#f0645a' : '#c98ae8'); spark(x, y, big ? 7 : 5, '#ffffff', big ? '#ffb45c' : '#f0a8ff'); } }
  for (const f of G.fx) {
    const x = Math.round(f.x) - L, y = Math.round(f.y) - TP, k = f.t / f.l, r = FXR.indexOf(f.k);
    if (r >= 0) g.drawImage(IMG.fx, Math.min(5, Math.floor(k * 6)) * 64, r * 96, 64, 96, x - 32, y - 80, 64, 96);
    else if (f.k === 'zap') { let a = x, b = y; for (let i = 1; i <= 4; i++) { const u = i / 4, nx = x + (f.x2 - f.x) * u + (i < 4 ? Math.sin(f.s * 50 + i * 2.4) * 5 : 0), ny = y + (f.y2 - f.y) * u + (i < 4 ? Math.cos(f.s * 70 + i * 3) * 4 : 0); line(a, b, nx, ny, '#63cdb9', 2); line(a, b, nx, ny, '#ffffff'); a = nx; b = ny; } }
    else if (f.k === 'whirl') { for (let j = 0; j < 2; j++) for (let i = 0; i < 60; i++) { const q = k * 9 + j * 3.14 - i * .035, w = 1 - i / 60, R = f.r * (.82 + .12 * w); g.fillStyle = i < 14 ? '#ffffff' : i < 34 ? '#ffeec4' : '#f4be8c'; g.fillRect(Math.round(x + Math.cos(q) * R), Math.round(y - 8 + Math.sin(q) * R / 2), 1 + Math.round(w * 4), 1 + Math.round(w * 3)); } }
    else if (f.k === 'rain') for (const [a, d, s] of f.s) { const u = (k - s) / .5; if (u < 0 || u > 1) continue; const X = x + Math.cos(a) * d * f.r, Y = y + Math.sin(a) * d * f.r / 2 - (1 - u) * 90; line(X + 3, Y - 12, X, Y, '#241927', 3); line(X + 4, Y - 12, X + 1, Y, '#dea878'); g.fillStyle = '#ffffff'; g.fillRect(Math.round(X), Math.round(Y), 2, 3); }
  }
  for (const s of G.txt) if (s.t >= 0) { const k = s.t / .8; if (k > .75 && Math.floor(s.t * 40) % 2) continue; g.drawImage(s.im, Math.round(s.x - L - s.im.width / 2), Math.round(s.y - TP - 22 * (1 - (1 - k) ** 2))); }
  const st = UI.stick; if (st && st.drag) { const d = Math.hypot(st.dx, st.dy), k = Math.min(1, 16 / d), x = Math.round(st.x + st.dx * k), y = Math.round(st.y + st.dy * k); ring1(st.x, st.y, 21, '#241927'); ring1(st.x, st.y, 20, '#fff3da'); for (let j = -7; j <= 7; j++) { const w = Math.round(Math.sqrt(56 - j * j)); g.fillStyle = '#241927'; g.fillRect(x - w, y + j, w * 2 + 1, 1); } for (let j = -6; j <= 6; j++) { const w = Math.round(Math.sqrt(40 - j * j)); g.fillStyle = j < -1 ? '#c9525c' : '#a93649'; g.fillRect(x - w, y + j, w * 2 + 1, 1); } }
}
function drawMini(c) {
  const q = c.getContext('2d'), k = c.width / MAP.W, fill = (col, x, y, w, h) => { q.fillStyle = col; q.fillRect(Math.round(x * k), Math.round(y * k), Math.round(w * k), Math.round(h * k)); };
  if (MAP.id === 'arena') { fill('#347060', 0, 0, 2000, 2000); q.fillStyle = '#9a8088'; q.beginPath(); q.ellipse(400 * k, 320 * k, 312 * k, 156 * k, 0, 0, 7); q.fill(); }
  else { fill('#7dab54', 0, 0, 2000, 2000); fill('#478563', 1040, 0, 1000, 2000); fill('#8c7870', 0, 30, 2000, 60); fill('#d3c4aa', 110, 480, 310, 160); for (const o of MAP.ponds) fill('#5fb4dc', o.x - o.r, o.y - o.r / 2, o.r * 2, o.r); fill('#6f97dd', 0, MAP.H - 30, 2000, 80); }
  for (const m of G.mobs) if (!m.dead) { q.fillStyle = m.leader || m.boss ? '#ffd76a' : '#e0605e'; q.fillRect(Math.floor(m.x * k), Math.floor(m.y * k), m.leader || m.boss ? 2 : 1, m.leader || m.boss ? 2 : 1); } q.fillStyle = '#241927'; q.fillRect(Math.round(P.x * k) - 2, Math.round(P.y * k) - 2, 5, 5); q.fillStyle = '#ffffff'; q.fillRect(Math.round(P.x * k) - 1, Math.round(P.y * k) - 1, 3, 3);
}
