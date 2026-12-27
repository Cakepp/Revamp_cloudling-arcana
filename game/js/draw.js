// Drawing. The canvas has one dot per game pixel and is scaled by a whole number, so every pixel stays square and sharp.
const cv = document.getElementById('c'), g = cv.getContext('2d');
const V = {n: 4, dpr: 1, w: 1, h: 1, L: 0, T: 0};
function fit() {                                                    // camera distance = same as the old game (Cake chose "far")
  V.dpr = window.devicePixelRatio || 1; const wide = innerWidth >= 900 ? 1 : 0; V.n = Math.max(1, Math.round((2 + wide) * V.dpr));
  V.w = Math.ceil(innerWidth * V.dpr / V.n); V.h = Math.ceil(innerHeight * V.dpr / V.n); cv.width = V.w; cv.height = V.h; cv.style.width = V.w * V.n / V.dpr + 'px'; cv.style.height = V.h * V.n / V.dpr + 'px';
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
function sprite(im, sx, sy, x, y, left, white) {                    // 64x64 cell with its foot at (32, 57) or (32, 53)
  const fy = im === IMG.mobs ? 57 : 53; let src = im, ax = sx, ay = sy;
  if (white) { fg.globalCompositeOperation = 'copy'; fg.drawImage(im, sx, sy, 64, 64, 0, 0, 64, 64); fg.globalCompositeOperation = 'source-atop'; fg.fillStyle = 'rgba(255,255,255,.75)'; fg.fillRect(0, 0, 64, 64); src = flash; ax = ay = 0; }
  if (left) { g.save(); g.translate(x, y); g.scale(-1, 1); g.drawImage(src, ax, ay, 64, 64, -32, -fy, 64, 64); g.restore(); } else g.drawImage(src, ax, ay, 64, 64, x - 32, y - fy, 64, 64);
}
function heroFrame() {
  if (P.dead) return P.dieT < .2 ? 25 : P.dieT < .5 ? 26 : 27; const a = P.act;
  if (a && !(P.moving && a.k === 'hurt')) {   // never slide in the hurt pose while walking away
    const k = Math.min(1, a.t / a.l); return a.k === 'atk' ? 11 + Math.min(5, Math.floor(k * 6)) : a.k === 'cast' ? 17 + Math.min(5, Math.floor(k * 6)) : 23 + (k > .5 ? 1 : 0); }
  if (P.moving) return Math.floor(P.step); return P.idle % 3.4 > 3.25 ? 9 : P.idle % 1.4 > .7 ? 8 : 10;
}
function mobFrame(m) {
  if (m.dead) return 17 + Math.floor(m.die / .09); if (m.fl > .04) return 16; if (m.busy > 0) { return m.busy > .3 ? 9 : 11 + Math.floor((.3 - m.busy) / .3 * 4); }
  if (m.lunge > 0) return 9 + Math.floor((1 - m.lunge / .36) * 6); return m.moving ? 8 + Math.floor(m.hop) % 8 : Math.floor(m.ph) % 8;
}
function draw() {
  if (!G.cam) G.cam = {x: P.x, y: P.y}; const sh = G.shake > 0 ? Math.round(Math.sin(G.t * 70) * 2) : 0;
  V.L = Math.round(clamp(G.cam.x - V.w / 2, 0, Math.max(0, MAP.W - V.w))) + sh; V.T = Math.round(clamp(G.cam.y - 14 - V.h / 2, 0, Math.max(0, MAP.H - V.h))); const {L, T: TP} = V;
  g.imageSmoothingEnabled = false; g.fillStyle = '#5b8a45'; g.fillRect(0, 0, V.w, V.h); g.drawImage(IMG.ground, -L, -TP);
  const vis = o => o.x > L - 110 && o.x < L + V.w + 110 && o.y > TP - 20 && o.y < TP + V.h + 215;
  for (const q of G.tele) { const r = q.r * T; disc(q.x - L, q.y - TP, r, 'rgba(214,52,72,.24)'); disc(q.x - L, q.y - TP, r * q.t / q.w, 'rgba(214,52,72,.3)'); oval(q.x - L, q.y - TP, r, '#ff8a80'); }
  const all = []; for (const o of MAP.scene) if (vis(o)) { all.push(o); const w = MAP.PROP[o.n][3]; if (w) disc(o.x - L, o.y - TP - 1, w, 'rgba(32,52,40,.32)'); }
  for (const m of G.mobs) if ((!m.dead || m.die < .45) && vis(m)) { all.push(m); if (!m.dead) { const f = mobFrame(m); disc(m.x - L, m.y - TP - 1, (f > 9 && f < 15 ? 9 : 12) * m.sc, 'rgba(32,52,40,.34)'); if (m === P.tg) { oval(m.x - L, m.y - TP - 1, 17 * m.sc, '#ffd76a'); oval(m.x - L, m.y - TP - 1, 18 * m.sc, '#a93649'); } } }
  for (const s of G.sums) { all.push(s); disc(s.x - L, s.y - TP - 1, 7, 'rgba(32,52,40,.28)'); }
  for (const d of G.drops) if (vis(d)) all.push(d); const bear = {...MAP.BEAR, bear: 1}; all.push(bear); disc(bear.x - L, bear.y - TP - 1, 14, 'rgba(32,52,40,.34)');
  all.push(P); disc(P.x - L, P.y - TP - 2, P.dead ? 14 : 9, 'rgba(32,52,40,.34)'); if (P.goal && !P.goal.f) oval(P.goal.x - L, P.goal.y - TP, 5, '#fff3da');
  for (const f of G.fx) if (f.k === 'ring') { const k = Math.min(1, f.t / f.l * 1.4); oval(f.x - L, f.y - TP, f.r * k, f.c, 2); oval(f.x - L, f.y - TP, f.r * k * .86, f.c); }
  all.sort((a, b) => a.y - b.y);
  for (const o of all) {
    const x = Math.round(o.x) - L, y = Math.round(o.y) - TP;
    if (o === P) {
      const up = P.jump ? Math.round(Math.sin(P.jump.t / P.jump.l * 3.14) * 16) : 0, hid = P.buffs.some(b => b.k === 'g_hide'); if (hid) g.globalAlpha = .5;
      sprite(P.sheet, heroFrame() * 64, P.dir * 64, x, y - up, P.left, P.fl > .06); g.globalAlpha = 1;
    } else if (o.d) {                                              // monster
      const k = o.lunge > 0 ? Math.sin((1 - o.lunge / .36) * 3.14) * .45 : 0, mx = x + Math.round((o.lx || 0) * k), my = y + Math.round((o.ly || 0) * k); sprite(IMG.mobs, mobFrame(o) * 64, o.row * 64, mx, my, o.left, !o.dead && o.fl > .1);
      if (o.slow > 0 && !o.dead) { g.fillStyle = '#d2f4ff'; for (let i = 0; i < 3; i++) g.fillRect(x - 8 + i * 8, y - 6 - Math.floor(G.t * 9 + i * 5) % 16, 2, 2); }
      if (!o.dead && (o.hp < o.mhp || o === P.tg)) { const w = o.leader ? 34 : 22, h = y - (o.leader ? 58 : 44); g.fillStyle = '#241927'; g.fillRect(x - w / 2 - 1, h - 1, w + 2, 5); g.fillStyle = '#5a3346'; g.fillRect(x - w / 2, h, w, 3); g.fillStyle = '#e0605e'; g.fillRect(x - w / 2, h, Math.max(1, Math.round(w * o.hp / o.mhp)), 3); g.fillStyle = '#ff9d8c'; g.fillRect(x - w / 2, h, Math.max(1, Math.round(w * o.hp / o.mhp)), 1); }
    } else if (o.sum) sprite(IMG.mobs, Math.floor(o.ph) % 4 * 64, 8 * 64, x, y - Math.round(Math.sin(o.ph * .6) * 2), o.left, o.fl > 0);
    else if (o.bear) { sprite(IMG.mobs, Math.floor(G.t * 2.4) % 4 * 64, 9 * 64, x, y); if (P.gold >= 15) { g.drawImage(IMG.icons, 20 * 28 + 7, 3, 14, 22, x - 7, y - 66 + Math.round(Math.sin(G.t * 3) * 2), 14, 22); } }
    else if (o.k) { const b = Math.round(Math.abs(Math.sin(Math.min(o.t, .5) * 6.28)) * 9); if (o.k === 'gold') { g.fillStyle = '#4a2a18'; g.fillRect(x - 4, y - 7 - b, 8, 7); g.fillRect(x - 3, y - 8 - b, 6, 9); g.fillStyle = '#ffd76a'; g.fillRect(x - 3, y - 7 - b, 6, 7); g.fillStyle = '#fff2b4'; g.fillRect(x - 2, y - 6 - b, 2, 3); g.fillStyle = '#dea448'; g.fillRect(x + 1, y - 4 - b, 1, 3); } else g.drawImage(IMG.icons, 20 * 28 + 6, 3, 16, 23, x - 8, y - 22 - b, 16, 23); }
    else {
      const im = IMG[o.n], [ax, ay] = MAP.PROP[o.n], X = x - ax, Y = y - ay, hide = im.height > 60 && P.y < o.y && Math.abs(P.x - (o.x - ax + im.width / 2)) < im.width / 2 && P.y - 20 > o.y - ay - 10; o.a = (o.a ?? 1) + ((hide ? .45 : 1) - (o.a ?? 1)) * .15; g.globalAlpha = o.a > .97 ? 1 : o.a; g.drawImage(im, X, Y); g.globalAlpha = 1;
    }
  }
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
  const q = c.getContext('2d'), k = c.width / MAP.W; q.fillStyle = '#7dab54'; q.fillRect(0, 0, c.width, c.height); q.fillStyle = '#478563'; q.fillRect(Math.round(1040 * k), 0, c.width, c.height); q.fillStyle = '#d3c4aa'; q.fillRect(Math.round(110 * k), Math.round(490 * k), Math.round(300 * k), Math.round(150 * k));
  for (const m of G.mobs) if (!m.dead) { q.fillStyle = m.leader ? '#ffd76a' : '#e0605e'; q.fillRect(Math.floor(m.x * k), Math.floor(m.y * k), m.leader ? 2 : 1, m.leader ? 2 : 1); } q.fillStyle = '#241927'; q.fillRect(Math.round(P.x * k) - 2, Math.round(P.y * k) - 2, 5, 5); q.fillStyle = '#ffffff'; q.fillRect(Math.round(P.x * k) - 1, Math.round(P.y * k) - 1, 3, 3);
}
