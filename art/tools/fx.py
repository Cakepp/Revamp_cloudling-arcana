"""Skill and hit effects. Cells 64x96, ground anchor (32, 80), 6 frames a row. Hard pixels only, no soft alpha."""
import math, random
from PIL import Image
CW, CH, AX, AY = 64, 96, 32, 80
ROWS = ['hit', 'fire', 'ice', 'bolt', 'holy', 'puff', 'heal', 'level', 'slash', 'arrow', 'summon']
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5)) + (255,)
class F:
    def __init__(s): s.im = Image.new('RGBA', (CW, CH)); s.p = s.im.load()
    def put(s, x, y, c):
        x, y = round(x), round(y)
        if 0 <= x < CW and 0 <= y < CH: s.p[x, y] = rgb(c)
    def star(s, x, y, r, c):                                     # 4-point sparkle, c = light -> dark
        R = int(r) + 1
        for b in range(-R, R + 1):
            for a in range(-R, R + 1):
                d = abs(a) + abs(b) + min(abs(a), abs(b)) * 1.4
                if d <= r: s.put(x + a, y + b, c[min(len(c) - 1, int(d / (r + .01) * len(c)))])
    def disc(s, x, y, rx, ry, c, hole=0):
        for b in range(-int(ry) - 1, int(ry) + 2):
            for a in range(-int(rx) - 1, int(rx) + 2):
                d = math.hypot(a / rx, b / ry)
                if hole <= d <= 1: s.put(x + a, y + b, c)
    def ball(s, x, y, r, c):
        for b in range(-int(r) - 1, int(r) + 2):
            for a in range(-int(r) - 1, int(r) + 2):
                if math.hypot(a, b) <= r: s.put(x + a, y + b, c[0 if a + b < -r * .5 else 1 if a + b < r * .7 else 2])
FIRE = ['#ffffff', '#fff0a8', '#ffb45c', '#f0645a', '#a93a5c']
ICE = ['#ffffff', '#d2f4ff', '#8fd0f5', '#4f8fd0', '#2f5a9c']
GOLD = ['#ffffff', '#fff2b4', '#ffd76a', '#dea448', '#8c582c']
def frame(kind, i):
    f = F(); rn = random.Random(kind); y = AY - 12
    if kind == 'hit':
        if i < 3: f.star(AX, y, (7, 12, 8)[i], GOLD[:3] + ['#f0915a'])
        for k in range(8):
            a = k * .785 + .3; d = 5 + i * 3.4
            if i: f.star(AX + math.cos(a) * d, y + math.sin(a) * d * .85, max(.6, 2.6 - i * .45), GOLD[1:4])
    if kind == 'arrow':
        if i < 2: f.star(AX, y, (5, 8)[i], ['#ffffff', '#e8ffd0', '#a9d383'])
        for k in range(6): a = k * 1.05; f.put(AX + math.cos(a) * (4 + i * 3), y + math.sin(a) * (3 + i * 2.5), '#e8ffd0'); f.put(AX + math.cos(a) * (3 + i * 3), y + math.sin(a) * (2 + i * 2.5), '#a9d383')
    if kind == 'fire':
        r = (6, 12, 16, 17, 0, 0)[i]
        if r:
            for k in range(11):
                a = k * .571 + .2; q = rn.uniform(.6, 1); f.ball(AX + math.cos(a) * r * q * .8, y + math.sin(a) * r * q * .7, r * .36 * (1 if i < 3 else .7), FIRE[2:5] if i > 1 else FIRE[1:4])
            if i < 3: f.star(AX, y, r * .95, FIRE[:3])
        for k in range(12):
            a = k * .524; d = 8 + i * 4.2
            if i > 1: f.star(AX + math.cos(a) * d, y + math.sin(a) * d * .8 - i, 3.2 - i * .4, FIRE[1:4])
    if kind == 'ice':
        g = (.35, .8, 1, 1, .75, .35)[i]
        f.disc(AX, AY, 20 * min(1, g + .2), 8 * min(1, g + .2), ICE[2], .82)
        for x, h, w in ((-13, 15, 3), (12, 17, 3.4), (-6, 24, 4), (6, 28, 4.4), (0, 14, 3.4)):
            H = h * g; b = AY + (3 if x in (0, -13, 12) else -2)
            for r in range(int(H)):
                k = r / H; W = w * (1 - k) ** .7 if k > .5 else w * (.8 + k * .25)
                for a in range(-int(W), int(W) + 1): f.put(AX + x + a + (x > 0) * k * 3 - (x < 0) * k * 3, b - r, ICE[4] if abs(a) >= int(W) else ICE[1] if a < 0 else ICE[2] if a < 2 else ICE[3])
        if i > 2:
            for k in range(8): f.star(AX + rn.randint(-20, 20), AY - rn.randint(4, 30) - i * 2, 2, ICE[:2])
    if kind == 'bolt':
        if i < 4:
            x = AX + 7
            pts = [(x, 0)]
            while pts[-1][1] < y: pts.append((AX + (-1) ** len(pts) * rn.uniform(2, 7) * (1 - pts[-1][1] / AY * .5), pts[-1][1] + rn.uniform(9, 14)))
            pts[-1] = (AX, AY - 4); w = (1, 3, 2, 1)[i]
            for c, e in (('#6a5ad0', w + 1.6), ('#ffe66a', w), ('#ffffff', w - 1.4)):
                if e <= 0: continue
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    for k in range(24):
                        X, Y = ax + (bx - ax) * k / 23, ay + (by - ay) * k / 23
                        for a in range(-int(e), int(e) + 1): f.put(X + a, Y, c)
        if i: f.disc(AX, AY - 2, 7 + i * 4, 3 + i * 1.7, ('#ffffff', '#fff6b0', '#ffe66a', '#c9a8ff', '#8f78e0')[i - 1], .78)
        if 0 < i < 4: f.star(AX, AY - 5, 13 - i * 2, ['#ffffff', '#fff6b0', '#ffe66a'])
    if kind == 'holy':
        w = (3, 9, 12, 11, 7, 2)[i]
        for Y in range(4, AY):
            k = Y / AY
            for a in range(-w, w + 1):
                e = abs(a) / w
                if e > .75 and (Y + a) % 2: continue
                if i > 3 and (Y + a + i) % 2: continue
                f.put(AX + a, Y, '#ffffff' if e < .35 else '#fff6cf' if e < .7 else '#ffe08a')
        f.disc(AX, AY, 8 + i * 3, 3.5 + i * 1.3, '#ffd76a', .8)
        for k in range(9): f.star(AX + rn.randint(-20, 20), AY - 6 - (rn.randint(0, 40) + i * 5) % 58, rn.choice((1, 2, 3)), GOLD[:3])
    if kind == 'puff':
        for k in range(7):
            a = k * .898; d = 5 + i * 2.6; r = (4, 5.4, 5, 4, 2.6, 1.2)[i] * (1 if k % 2 else .8)
            f.ball(AX + math.cos(a) * d, y + 2 + math.sin(a) * d * .6 - i, r, ['#ffffff', '#f1ecf4', '#c8bfd6'])
    if kind == 'heal':
        f.disc(AX, AY, 9 + i * 2.4, 4 + i, '#8df0a8', .84)
        for k in range(8):
            X, Y = AX + rn.randint(-16, 16), AY - (rn.randint(0, 20) + i * 7) % 54
            for a, b in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (2, 0), (-2, 0), (0, 2), (0, -2)):
                if k % 2 or abs(a) + abs(b) < 2: f.put(X + a, Y + b, '#ffffff' if not (a or b) else '#a8ffc0' if abs(a) + abs(b) < 2 else '#4fc97a')
    if kind == 'level':
        f.disc(AX, AY, 10 + i * 3.6, 4 + i * 1.6, GOLD[1 + i // 2], .84)
        for k in range(14):
            a = k * .449; q = (i * 9 + rn.randint(0, 30)); f.star(AX + math.cos(a) * 17, AY + math.sin(a) * 6 - q, 3.4 - i * .35, GOLD[:4])
            for t in range(4): f.put(AX + math.cos(a) * 17, AY + math.sin(a) * 6 - q + 3 + t, GOLD[2])
    if kind == 'slash':
        for a0, s in ((-2.4, 1), (-.75, -1)):
            for k in range(46):
                u = k / 45; w = math.sin(u * math.pi) * (2.6 - i * .4); e = (u - .5) * 38
                if u > (i + 1) / 3: continue
                for v in range(-int(w) - 1, int(w) + 2):
                    if abs(v) <= w and not (i > 3 and k % 2): f.put(AX + e * s * .8 + v, y + e * .75 + (u - .5) ** 2 * 8, ['#ffffff', '#ffe3c0', '#f0915a'][min(2, abs(v) + i // 3)])
        if i in (2, 3): f.star(AX, y, 9, GOLD[:4])
    if kind == 'summon':
        f.disc(AX, AY, 6 + i * 3, 2.6 + i * 1.3, '#63cdb9', .8)
        for k in range(10): a = k * .628 + i * .5; f.star(AX + math.cos(a) * (18 - i * 2), AY - 8 - i * 3 + math.sin(a) * 8, 3 - i * .3, ['#ffffff', '#c9fff0', '#63cdb9'])
    return f.im
def sheet():
    s = Image.new('RGBA', (CW * 6, CH * len(ROWS)))
    for r, k in enumerate(ROWS):
        for i in range(6): s.paste(frame(k, i), (i * CW, r * CH))
    return s
