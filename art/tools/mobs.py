"""Monsters for the revamp sample, drawn by code at native size to sit next to the hero:
closed 1px dark coloured outline, 5-tone ramp lit from the top left, soft round clusters (no hard facets).
Cells are 48x48, foot anchor (24, 43). Each mob returns 16 frames: 0-7 idle, 8-15 hop."""
import math
from PIL import Image
C, FX, FY = 48, 24, 43
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
JELLY = {
 'mint':  dict(r=['#1f7f86', '#36a9a3', '#5fd0bd', '#97ecd3', '#d6fdec'], ol='#143a45', glow='#8ff5d6', cheek='#ff9db0'),
 'straw': dict(r=['#a8305a', '#d64f77', '#f47e9a', '#ffaebb', '#ffe0e2'], ol='#4a1530', glow='#ffc2b8', cheek='#ff5f7c'),
}
LEAF = dict(r=['#3b7a3a', '#5fa844', '#93d158', '#cdf08a'], ol='#1d4028')
CAP = dict(r=['#8e2b45', '#c24350', '#e56a55', '#f79a6a', '#ffcf9a'], ol='#3f1530')
STEM = dict(r=['#b98a72', '#dfb793', '#f6dcb8', '#fff3da'], ol='#4b2a35')
SPOT = ['#e8c6a6', '#fff4dc']
EYE, EYE2, W = '#2a1a33', '#5b4a7a', '#ffffff'

# idle: gentle squash; hop: crouch, leap, land. (squash, lift, blink)
MOVE = [(.00, 0, 0), (.02, 0, 0), (.05, 0, 0), (.07, 0, 0), (.07, 0, 1), (.04, 0, 0), (.01, 0, 0), (-.01, 0, 0),
        (.10, 0, 0), (.16, 0, 0), (-.10, 3, 0), (-.12, 7, 0), (-.05, 9, 0), (-.02, 7, 0), (-.04, 3, 0), (.15, 0, 1)]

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
        if blink:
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

def jelly(k, pal):
    P = JELLY[pal]; sq, lift, bl = MOVE[k]; base = FY - lift
    rx, h = 13.2 * (1 + sq), 20.5 * (1 - sq); cx = FX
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
    eyes(cv, cx, round(base - h * .53), 4, bl, P['ol'], P['cheek'])
    top = Cv(); top.over(sprout(cx, round(base - h) , (0, 0, 1, 1, 0, 0, -1, -1)[k % 8])); top.over(cv)
    return top.image()

def mush(k):
    sq, lift, bl = MOVE[k]; base = FY - lift; cx = FX
    out = Cv()
    for sx in (-1, 1):                                                      # feet
        out.over(blob(cx + sx * 4, base + (1 if lift else 0), 3, 4, STEM['r'][:1] + STEM['r'][:1] + STEM['r'][1:3] + STEM['r'][2:3], STEM['ol']))
    sh = 13 * (1 - sq)
    st = blob(cx, base - 2, 7.6 * (1 + sq), sh, [STEM['r'][0], STEM['r'][1], STEM['r'][2], STEM['r'][2], STEM['r'][3]], STEM['ol'], wide=.5)
    ey = round(base - 2 - sh * .62)
    eyes(st, cx, ey, 3, bl, STEM['ol'], '#f59a8c')
    out.over(st)
    ch = 14.5 * (1 - sq * .8); cb = round(base - 2 - sh * .66); rx = 14.2 * (1 + sq * .8)
    cap = blob(cx, cb, rx, ch, CAP['r'], CAP['ol'], wide=.72)
    ks = set(cap.p)
    for u, v, a, b in ((-.42, .60, 3.3, 2.5), (.34, .72, 2.7, 1.9), (.66, .34, 2.2, 1.9), (-.86, .28, 1.7, 1.7), (.02, .28, 2.0, 1.4)):
        X, Y = cx + rx * u, cb - ch * v
        for (x, y) in ks:
            dx, dy = (x + .5 - X) / a, (y + .5 - Y) / b
            if dx * dx + dy * dy <= 1: cap.put(x, y, SPOT[0] if dx + dy > .75 or u > .5 else SPOT[1], CAP['ol'])
    for (x, y) in ks:                                                       # gills: dark lip under the cap
        if (x, y + 1) not in ks: cap.put(x, y, CAP['r'][0], CAP['ol'])
    out.over(cap)
    return out.image()

ROCK = dict(r=['#5d5a6e', '#7d7a8a', '#a09a9f', '#c2b9b2', '#e0d6c6'], ol='#2e2a3c')
def rock(big):
    """Round river stone with a moss cap, 48x48, same foot anchor as the mobs."""
    P = ROCK; cv = Cv()
    parts = [(20, 11.5, 17), (33, 8, 10)] if big else [(24, 8.5, 9.5)]
    for cx, rx, h in parts: cv.over(blob(cx, FY, rx, h, P['r'], P['ol'], wide=.6))
    cx, rx, h = parts[0]
    for (x, y) in list(cv.p):
        u, v = (x + .5 - cx) / rx, (FY - y) / h
        if v > .80 - .10 * math.sin(x * 1.7) and u < .55: cv.put(x, y, LEAF['r'][2 if v > .9 and u < 0 else 1], LEAF['ol'])
    for a, b in ((0, 0), (1, 1), (1, 2), (2, 3)): cv.put(cx + 2 + a, FY - round(h * .55) + b, P['r'][1], P['ol'])
    return cv.image()

MOBS = [lambda k: jelly(k, 'mint'), lambda k: jelly(k, 'straw'), mush]
def sheet():
    s = Image.new('RGBA', (C * 16, C * len(MOBS)))
    for r, m in enumerate(MOBS):
        for k in range(16): s.paste(m(k), (k * C, r * C))
    return s
