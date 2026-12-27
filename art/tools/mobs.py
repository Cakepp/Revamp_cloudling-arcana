"""Monsters for the revamp sample, drawn by code at native size to sit next to the hero:
closed 1px dark coloured outline, 5-tone ramp lit from the top left, soft round clusters (no hard facets).
Cells are 64x64, foot anchor (32, 57). 22 frames each: 0-7 idle, 8-15 hop, 16 hit, 17-21 melt away.
Rows: jelly, pjelly, mush, bmush, then the same four as pack leaders (drawn bigger, with a crown), then the summoned wisp and the shop bear (4 frames each)."""
import math, random
from PIL import Image
C, FX, FY = 64, 32, 57
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
JELLY = {
 'mint':  dict(r=['#1f7f86', '#36a9a3', '#5fd0bd', '#97ecd3', '#d6fdec'], ol='#143a45', glow='#8ff5d6', cheek='#ff9db0'),
 'straw': dict(r=['#a8305a', '#d64f77', '#f47e9a', '#ffaebb', '#ffe0e2'], ol='#4a1530', glow='#ffc2b8', cheek='#ff5f7c'),
}
LEAF = dict(r=['#3b7a3a', '#5fa844', '#93d158', '#cdf08a'], ol='#1d4028')
CAP = dict(r=['#8e2b45', '#c24350', '#e56a55', '#f79a6a', '#ffcf9a'], ol='#3f1530')
CAPS = {'red': CAP, 'violet': dict(r=['#4a3478', '#7552c9', '#a77bff', '#c9a6ff', '#ead8ff'], ol='#241a45')}
STEM = dict(r=['#b98a72', '#dfb793', '#f6dcb8', '#fff3da'], ol='#4b2a35')
SPOT = ['#e8c6a6', '#fff4dc']
EYE, EYE2, W = '#2a1a33', '#5b4a7a', '#ffffff'

# idle: gentle squash; hop: crouch, leap, land. (squash, lift, blink)
MOVE = [(.00, 0, 0), (.02, 0, 0), (.05, 0, 0), (.07, 0, 0), (.07, 0, 1), (.04, 0, 0), (.01, 0, 0), (-.01, 0, 0),
        (.10, 0, 0), (.16, 0, 0), (-.10, 3, 0), (-.12, 7, 0), (-.05, 9, 0), (-.02, 7, 0), (-.04, 3, 0), (.15, 0, 1), (.13, 0, 2)]
CROWN = ["3...3...3", "32.232.23", "322222221", "211111110"]
GOLD = ['#8c582c', '#dea448', '#ffd76a', '#fff2b4']

class Cv:
    def __init__(s): s.p = {}
    def put(s, x, y, c, ol):
        x, y = int(x), int(y)
        if 0 <= x < C and 0 <= y < C: s.p[x, y] = (rgb(c), ol)
    def over(s, o):                       # lay o on top, with o's own outline kept between the parts
        for q in o.edge(): s.p[q[0]] = q[1]
        s.p.update(o.p)
    def edge(s):
        e = {}
        for (x, y), (_, ol) in s.p.items():
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + a, y + b)
                if q not in s.p and ol: e[q] = (rgb(ol), None)
        return list(e.items())
    def image(s):
        im = Image.new('RGBA', (C, C)); px = im.load()
        for (x, y), (c, _) in s.edge() + list(s.p.items()):
            if 0 <= x < C and 0 <= y < C: px[x, y] = c + (255,)
        return im

def blob(cx, base, rx, h, ramp, ol, wide=.62, cut=(.20, .48, .74, .92), pw=2.0):
    """Dome that is widest at `wide` of its height and has a soft flat foot, shaded as a ball."""
    cv = Cv(); cy = base - h * (1 - wide)
    for y in range(int(base - h) - 1, int(base) + 1):
        for x in range(int(cx - rx) - 2, int(cx + rx) + 3):
            dx = (x + .5 - cx) / rx; Y = y + .5 - cy
            dy = Y / (h * wide) if Y < 0 else Y / (h * (1 - wide))
            if (abs(dx) ** 2 + abs(dy) ** 2 if Y < 0 else abs(dx) ** 2.7 + abs(dy) ** 2.7) > 1: continue
            d = math.hypot((dx + .36) / 1.42, (dy * .80 + .46) / 1.42)      # distance from the lit spot
            v = 1 - d ** pw
            i = sum(v > k for k in cut)
            cv.put(x, y, ramp[i], ol)
    return trim(cv)

def eyes(cv, cx, y, gap, blink, ol, cheek):
    for sx in (-1, 1):
        x = cx + sx * gap - (1 if sx < 0 else 0)
        if blink == 2:                                                       # hit: squeezed shut  > <
            for a, b in ((0, 0), (1, 1), (2, 2), (1, 3), (0, 4)): cv.put(x + (a if sx < 0 else 1 - a), y + b - 1, EYE, ol)
        elif blink:
            for a in (-1, 0, 1): cv.put(x + a, y + 2, EYE, ol)
        else:
            for a in range(2):
                for b in range(4): cv.put(x + a, y + b, EYE, ol)
            cv.put(x, y, W, ol); cv.put(x + 1, y + 3, EYE2, ol)
        for a in range(2):
            q = (cx + sx * (gap + 3) + sx * a, y + 4)
            if q in cv.p: cv.put(*q, cheek, ol)
    for a, b in ((-1, 0), (0, 1), (1, 0)): cv.put(cx + a, y + 4 + b, EYE, ol)

def trim(cv):
    """Remove 1px nubs where the curve just touches a new column."""
    for q in [q for q in cv.p if sum((q[0] + a, q[1] + b) in cv.p for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) < 2]: del cv.p[q]
    for sx in (min, max):
        X = sx(x for x, _ in cv.p); col = [q for q in cv.p if q[0] == X]
        if len(col) < 4:
            for q in col: del cv.p[q]
    return cv

def sprout(cx, y, sway):
    cv = Cv(); r = LEAF['r']; o = LEAF['ol']
    for b in range(3): cv.put(cx, y - b, r[1], o)
    L = ["..23.", ".2332", "12221", ".110."]
    for j, row in enumerate(L):
        for i, ch in enumerate(row):
            if ch == '.': continue
            cv.put(cx + 1 + i + (sway > 0), y - 5 + j - (sway > 0), r[int(ch)], o)
            cv.put(cx - 1 - i + (sway < 0) * -1, y - 4 + j - (sway < 0), r[max(0, int(ch) - (i > 2))], o)
    return cv

def crown(cx, y):
    cv = Cv()
    for j, row in enumerate(CROWN):
        for i, ch in enumerate(row):
            if ch != '.': cv.put(cx - 4 + i, y - 4 + j, GOLD[int(ch)], '#4a2a18')
    cv.put(cx, y - 2, '#e0486a', '#4a2a18'); return cv

def jelly(k, pal, z=1):
    P = JELLY[pal]; sq, lift, bl = MOVE[k]; base = FY - lift
    rx, h = 13.2 * z * (1 + sq), 20.5 * z * (1 - sq); cx = FX
    cv = blob(cx, base, rx, h, P['r'], P['ol'])
    keys = set(cv.p)
    # light passing through the jelly: a soft glow low on the shaded side, and a paler foot
    for (x, y) in keys:
        dx = (x + .5 - cx - rx * .42) / (rx * .44); dy = (y + .5 - base + h * .17) / (h * .115)
        if dx * dx + dy * dy <= 1: cv.put(x, y, P['r'][2], P['ol'])
    # window highlight
    hx, hy = round(cx - rx * .52), round(base - h * .80)
    for a, b in ((1, 0), (2, 0), (3, 0), (0, 1), (1, 1), (2, 1), (-1, 2), (0, 2), (-1, 3)): cv.put(hx + a, hy + b, W, P['ol'])
    cv.put(hx - 1, hy + 5, W, P['ol'])
    for u, v in ((.62, .62), (.45, .76)): cv.put(round(cx + rx * u), round(base - h * v), P['glow'], P['ol'])
    eyes(cv, cx, round(base - h * .53), round(4 * z), bl, P['ol'], P['cheek'])
    top = Cv()
    if z == 1: top.over(sprout(cx, round(base - h), (0, 0, 1, 1, 0, 0, -1, -1)[k % 8]))
    top.over(cv)
    if z > 1: top.over(crown(cx, round(base - h) + 1))
    return top.image()

def mush(k, pal='red', z=1, face=True):
    CAP = CAPS[pal]
    sq, lift, bl = MOVE[k]; base = FY - lift; cx = FX
    out = Cv()
    for sx in (-1, 1):                                                      # feet
        out.over(blob(cx + sx * 4 * z, base + (1 if lift else 0), 3 * z, 4 * z, STEM['r'][:1] + STEM['r'][:1] + STEM['r'][1:3] + STEM['r'][2:3], STEM['ol']))
    sh = 13 * z * (1 - sq)
    st = blob(cx, base - 2, 7.6 * z * (1 + sq), sh, [STEM['r'][0], STEM['r'][1], STEM['r'][2], STEM['r'][2], STEM['r'][3]], STEM['ol'], wide=.5)
    ey = round(base - 2 - sh * .62)
    if face: eyes(st, cx, ey, round(3 * z), bl, STEM['ol'], '#f59a8c')
    out.over(st)
    ch = 14.5 * z * (1 - sq * .8); cb = round(base - 2 - sh * .66); rx = 14.2 * z * (1 + sq * .8)
    cap = blob(cx, cb, rx, ch, CAP['r'], CAP['ol'], wide=.72)
    ks = set(cap.p)
    for u, v, a, b in ((-.42, .60, 3.3, 2.5), (.34, .72, 2.7, 1.9), (.66, .34, 2.2, 1.9), (-.86, .28, 1.7, 1.7), (.02, .28, 2.0, 1.4)):
        X, Y = cx + rx * u, cb - ch * v
        for (x, y) in ks:
            dx, dy = (x + .5 - X) / a / z, (y + .5 - Y) / b / z
            if dx * dx + dy * dy <= 1: cap.put(x, y, SPOT[0] if dx + dy > .75 or u > .5 else SPOT[1], CAP['ol'])
    for (x, y) in ks:                                                       # gills: dark lip under the cap
        if (x, y + 1) not in ks: cap.put(x, y, CAP['r'][0], CAP['ol'])
    out.over(cap)
    if z > 1 and face: out.over(crown(cx, round(cb - ch) + 1))
    return out.image()

ROCK = dict(r=['#5d5a6e', '#7d7a8a', '#a09a9f', '#c2b9b2', '#e0d6c6'], ol='#2e2a3c')
def rock(big):
    """Round river stone with a moss cap, 64x64, same foot anchor as the mobs."""
    P = ROCK; cv = Cv()
    parts = [(28, 11.5, 17), (41, 8, 10)] if big else [(32, 8.5, 9.5)]
    for cx, rx, h in parts: cv.over(blob(cx, FY, rx, h, P['r'], P['ol'], wide=.6))
    cx, rx, h = parts[0]
    for (x, y) in list(cv.p):
        u, v = (x + .5 - cx) / rx, (FY - y) / h
        if v > .80 - .10 * math.sin(x * 1.7) and u < .55: cv.put(x, y, LEAF['r'][2 if v > .9 and u < 0 else 1], LEAF['ol'])
    for a, b in ((0, 0), (1, 1), (1, 2), (2, 3)): cv.put(cx + 2 + a, FY - round(h * .55) + b, P['r'][1], P['ol'])
    return cv.image()


def spirit(k):
    """Summoned wisp, 4 frames, floating: bunny ears, a tail of light and a tiny face."""
    r = ['#2b8f93', '#4cc3b4', '#8ff0d6', '#c9fff0', '#ffffff']; ol = '#17545e'; up = (0, 1, 2, 1)[k]; y = FY - 14 - up; cv = Cv()
    for i in range(7): cv.over(blob(FX - 3 - i + (k > 1), y + 2 + i, max(1.2, 3.4 - i * .4), max(2, 5 - i * .6), r, ol)) if i % 2 == 0 else None
    for sx in (-1, 1): cv.over(blob(FX + sx * 4, y - 11 + (k == 2), 2.2, 9, r, ol))
    b = blob(FX, y, 8, 13.5, r, ol, wide=.55); eyes(b, FX, y - 8, 3, 0, ol, '#ff9db0'); cv.over(b); return cv.image()

def bear(k):
    """Shopkeeper bear, 4 frames of breathing."""
    r = ['#6b4030', '#94603f', '#b9834f', '#d9a86c', '#f0cf96']; ol = '#33202a'; d = (0, 0, 1, 1)[k]; out = Cv()
    for sx in (-1, 1): out.over(blob(FX + sx * 5, FY, 4.4, 6, r[:4] + r[3:4], ol))
    b = blob(FX, FY - 2, 12, 19 - d, r, ol, wide=.45)
    for (x, y) in list(b.p):                                                 # apron
        if abs(x + .5 - FX) < 8 - max(0, FY - 12 - y) * .5 and FY - 17 < y < FY - 4: b.put(x, y, '#3f9d97' if (x - FX) // 3 % 2 else '#fff3da', ol)
    out.over(b)
    for sx in (-1, 1): out.over(blob(FX + sx * 12, FY - 7 + d, 3.4, 9, r, ol))
    h = Cv()
    for sx in (-1, 1): h.over(blob(FX + sx * 9, FY - 31 + d, 4.2, 7, r, ol))
    f = blob(FX, FY - 15 + d, 13, 20, r, ol, wide=.55); y = FY - 28 + d
    for a in range(-4, 5):
        for c in range(6):
            if (a / 4.6) ** 2 + ((c - 2.5) / 3.2) ** 2 <= 1: f.put(FX + a, y + 4 + c, '#fbe6bf', ol)
    for sx in (-1, 1):
        for c in range(3): f.put(FX + sx * 6 - (sx < 0), y + 2 + c, EYE, ol); f.put(FX + sx * 6 - (sx < 0) + 1, y + 2 + c, EYE, ol)
        f.put(FX + sx * 6 - (sx < 0), y + 2, W, ol)
        for a in range(2): f.put(FX + sx * 9 + a - (sx < 0), y + 6, '#f08f7c', ol)
    for a in (-1, 0, 1): f.put(FX + a, y + 4, EYE, ol)
    f.put(FX, y + 5, EYE, ol); f.put(FX - 1, y + 7, EYE, ol); f.put(FX + 1, y + 7, EYE, ol); f.put(FX, y + 6, EYE, ol)
    h.over(f); out.over(h); return out.image()

def melt(im, i):
    """Frame i (1-5) of breaking up into floating pixels, from the top down."""
    rn = random.Random(7); o = Image.new('RGBA', im.size); a, b = im.load(), o.load(); y0, y1 = im.getbbox()[1], im.getbbox()[3]
    for y in range(C):
        for x in range(C):
            v = rn.random()
            if not a[x, y][3]: continue
            q = i / 5 * 1.5 - (y - y0) / (y1 - y0) * .5
            if v > q: X, Y, c = x, y, a[x, y]
            elif v > q - .3 and (x + y) % 2 == 0: X, Y, c = x + round((x - FX) * .12 * i), y - round((q - v) * 24) - i, tuple(min(255, w + 60) for w in a[x, y][:3]) + (255,)
            else: continue
            if 0 <= X < C and 0 <= Y < C: b[X, Y] = c
    return o

MOBS = [lambda k: jelly(k, 'mint'), lambda k: jelly(k, 'straw'), lambda k: mush(k), lambda k: mush(k, 'violet'),
        lambda k: jelly(k, 'mint', 1.45), lambda k: jelly(k, 'straw', 1.45), lambda k: mush(k, 'red', 1.45), lambda k: mush(k, 'violet', 1.45)]
def row(m):
    fr = [m(k) for k in range(17)]; return fr + [melt(fr[16], i) for i in range(1, 6)]
def sheet():
    s = Image.new('RGBA', (C * 22, C * (len(MOBS) + 2)))
    for r, m in enumerate(MOBS):
        for k, im in enumerate(row(m)): s.paste(im, (k * C, r * C))
    for k in range(4): s.paste(spirit(k), (k * C, len(MOBS) * C)); s.paste(bear(k), (k * C, (len(MOBS) + 1) * C))
    return s
