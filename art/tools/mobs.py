"""Monsters for the revamp sample, drawn by code at native size to sit next to the hero:
closed 1px dark coloured outline, 5-tone ramp lit from the top left, soft round clusters (no hard facets).
Cells are 64x64, foot anchor (32, 57). 22 frames each: 0-7 idle, 8-15 hop, 16 hit, 17-21 melt away.
Rows: jelly, pjelly, mush, bmush, then the same four as pack leaders (drawn bigger, with a crown), then the summoned wisp and the shop bear (4 frames each)."""
import math, random
from PIL import Image
C, FX, FY = 64, 32, 57
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
# Colours, faces and outlines follow the old game's monsters (Cake, 27 Dec: "make them like the old ones"), redrawn at the new size.
# r = dark -> light: under side, shade, body, rim light, shine
JELLY = {
 'mint':  dict(r=['#4a9f90', '#57bda8', '#6fe0c8', '#97e9d7', '#ffffff'], ol='#28514a', cheek='#ff9fb8'),
 'straw': dict(r=['#c0708a', '#e0899f', '#ff9cb5', '#ffb8ca', '#ffffff'], ol='#5c3841', cheek='#ff7894'),
}
LEAF = dict(r=['#4f9a45', '#7fd06a', '#a5e88a', '#d2f7b0'], ol='#334e27')
CAPS = {'red': dict(r=['#a8353f', '#c8464f', '#ff6b6b', '#ff9494', '#ffffff'], ol='#5c2727'),
        'violet': dict(r=['#5a3ea6', '#7552c9', '#a77bff', '#c0a0ff', '#ffffff'], ol='#3c2c5c')}
STEM = dict(r=['#c8bda0', '#e0d6bc', '#fff3d6', '#fff3d6', '#fffaea'], ol='#5c574d')
FOOT = dict(r=['#5a3a2a', '#7d5540', '#a07a68'], ol='#2e1c18')
SPOT = ['#f0dcd8', '#ffffff']
MOUTH = '#ff7f96'
def mix(a, b, k=.5): return '#%02x%02x%02x' % tuple(round(x + (y - x) * k) for x, y in zip(rgb(a), rgb(b)))
SMALL, LEAD = 1.24, 1.6                          # size of a normal monster and a pack leader (1 = 29 px wide)
EYE, EYE2, W = '#2a1a22', '#52364a', '#ffffff'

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
    """Old small face, only for the wisp."""
    for sx in (-1, 1):
        x = cx + sx * gap - (1 if sx < 0 else 0)
        for a in range(2):
            for b in range(4): cv.put(x + a, y + b, EYE, ol)
        cv.put(x, y, W, ol); cv.put(x + 1, y + 3, EYE2, ol)
        for a in range(2):
            q = (cx + sx * (gap + 3) + sx * a, y + 4)
            if q in cv.p: cv.put(*q, cheek, ol)
    for a, b in ((-1, 0), (0, 1), (1, 0)): cv.put(cx + a, y + 4 + b, EYE, ol)

def face(cv, cx, y, gap, blink, ol, cheek, big=0):
    """Face of the old game: chunky dark eyes with a white glint on the inner top corner, pink cheeks, small pink mouth.
    Drawn mirrored around the line between columns cx-1 and cx; y = top of the eyes, gap = clear columns from the middle to an eye."""
    n = 3 + big; X = lambda s, i: cx + i if s > 0 else cx - 1 - i
    for s in (-1, 1):
        if blink == 2:                                                       # hit: squeezed shut  > <
            for j, i in enumerate((2, 1, 0, 1, 2)):
                for e in (0, 1): cv.put(X(s, gap + i + e), y + j - 1, EYE, ol)
        elif blink:
            for i in range(n): cv.put(X(s, gap + i), y + n - 1, EYE, ol); cv.put(X(s, gap + i), y + n - 2, EYE, ol) if i in (0, n - 1) else None
        else:
            for i in range(n):
                for j in range(n + 1):
                    if (i, j) in ((0, n), (n - 1, 0)): continue
                    cv.put(X(s, gap + i), y + j, W if i < 1 + min(big, 1) and j < 2 else EYE2 if big and j == n - 1 and 0 < i < n - 1 else EYE, ol)
        for i in range(2 + min(big, 1)):
            for j in range(2):
                q = (X(s, gap + n + i), y + n + j)
                if q in cv.p: cv.put(*q, cheek, ol)
    for i in range(-2, 2):
        for j in range(2 if blink != 2 else 3): 
            if not (j == 1 and blink != 2 and i in (-2, 1)): cv.put(cx + i, y + n + j, MOUTH if j < 1 else '#e8637f', ol)


def dome(top, W, wide=.66, foot=.28):
    """Outline W wide (half) and `top` rows high in old-game pixels: round on top, widest at `wide`, pulled in a little at the foot."""
    return lambda v: W * (1 - abs((wide - v) / wide) ** 2.2) ** (1 / 2.05) if v < wide else W * (1 - ((v - wide) / (1 - wide)) ** 2.6 * foot), top

def shape(cx, base, prof, sx, sy, P):
    """Body from an outline (see dome), shaded like the old monsters: flat body colour, a light rim round the top, a darker foot and right side."""
    cv = Cv(); fn, rows = prof; H = round(rows * sy); w = [max(1, round(fn((y + .5) / H) * sx)) for y in range(H)]
    r = P['r']; y0 = round(base) - H; tone = [r[0], r[1], mix(r[1], r[2]), r[2], mix(r[2], r[3], .55), r[3], mix(r[3], r[4], .35)]
    for j, n in enumerate(w):
        for i in range(-n, n): cv.put(cx + i, y0 + j, r[2], P['ol'])
    ks = set(cv.p)
    for (x, y) in ks:
        j = y - y0; u = (x + .5 - cx) / w[j]; v = 2 * (j + .5) / H - 1; inn = min(w[max(0, j - 2)], w[j]) if j > 1 else 0
        q = .42 * u + .62 * v + .42 * (u * u * abs(u) + max(0, v) ** 3)                 # 0 = plain body, + = turned away from the light
        c = 0 if q > 1.12 or j == H - 1 else 1 if q > .84 else 2 if q > .58 else 3 if q > -.36 else 4
        if (abs(x + .5 - cx) > inn - .6 and v < .1) or j < 2: c = 6 if u < 0 and v < -.35 else 5 if u < .75 else 4
        cv.put(x, y, tone[c], P['ol'])
    return cv, y0, w

def trim(cv):
    """Remove 1px nubs where the curve just touches a new column."""
    for q in [q for q in cv.p if sum((q[0] + a, q[1] + b) in cv.p for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) < 2]: del cv.p[q]
    for sx in (min, max):
        X = sx(x for x, _ in cv.p); col = [q for q in cv.p if q[0] == X]
        if len(col) < 4:
            for q in col: del cv.p[q]
    return cv

def sprout(cx, y, sway):
    """One small leaf leaning right, as on the old jelly."""
    cv = Cv(); r = LEAF['r']; o = LEAF['ol']
    for j, row in enumerate(["...233.", "..23332", ".123321", ".1121..", ".11....", ".1....."]):
        for i, ch in enumerate(row):
            if ch != '.': cv.put(cx - 1 + i + (sway if j < 3 else 0), y - 5 + j, r[int(ch)], o)
    return cv

def crown(cx, y):
    cv = Cv()
    for j, row in enumerate(CROWN):
        for i, ch in enumerate(row):
            if ch != '.': cv.put(cx - 4 + i, y - 4 + j, GOLD[int(ch)], '#4a2a18')
    cv.put(cx, y - 2, '#e0486a', '#4a2a18'); return cv

def jelly(k, pal, z=SMALL):
    P = JELLY[pal]; sq, lift, bl = MOVE[k]; cx = FX; big = 1 + (z > 1.5)
    cv, y0, w = shape(cx, FY - lift, dome(10, 8.3), 1.72 * z * (1 + sq), 1.9 * z * (1 - sq), P); H = len(w)
    hy = y0 + round(H * .17); hx = cx - w[round(H * .17)] + round(3 * z)                                           # shine, top left
    for j, (a, n) in enumerate([(2, 4), (0, 5), (-1, 4), (-1, 2)] if big < 1 else [(3, 6), (1, 7), (0, 7), (-1, 5), (-2, 4), (-2, 2)]):
        for i in range(n):
            if (hx + a + i, hy + j) in cv.p: cv.put(hx + a + i, hy + j, W, P['ol'])
    for u, v in ((.56, .30), (.68, .44), (.40, .20)):                      # small bubbles inside, right
        x, y = cx + round(w[H // 2] * u), y0 + round(H * v); cv.put(x, y, mix(P['r'][3], W, .5), P['ol'])
        if u < .6 and v > .25:
            for a, b in ((1, 0), (0, 1)): cv.put(x + a, y + b, P['r'][3], P['ol'])
    for i in range(-round(3 * z), round(3 * z)): cv.put(cx + round(w[-1] * .3) + i, y0 + H - 3, P['r'][2], P['ol'])      # light coming through at the foot
    face(cv, cx, y0 + round(H * .42), 4 + big, bl, P['ol'], P['cheek'], big)
    top = Cv()
    if big < 2: top.over(sprout(cx + 1, y0, (0, 0, 1, 1, 0, 0, -1, -1)[k % 8]))
    top.over(cv)
    if big > 1: top.over(crown(cx, y0 + 1))
    return top.image()

# old mushroom steps with its feet instead of hopping: (squash, lift, left foot, right foot)
STEP = [(0, 0, 0, 0), (.02, 0, 1, 0), (-.02, 1, 2, 0), (-.01, 1, 1, 0), (0, 0, 0, 0), (.02, 0, 0, 1), (-.02, 1, 0, 2), (-.01, 1, 0, 1)]
def mush(k, pal='red', z=SMALL, face_=True):
    P = CAPS[pal]; sq, lift, bl = MOVE[k]; a = b = 0; cx = FX; big = 1 + (z > 1.5) + 2 * (z > 2.5)
    if 8 <= k < 16: sq, lift, a, b = STEP[k - 8]; bl = 0
    base = FY - lift; out = Cv()
    for s, up in ((-1, a), (1, b)):                                          # brown feet
        for j in range(round(4 * z)):
            for i in range(round(4 * z)):
                if j == round(4 * z) - 1 and i in (0, round(4 * z) - 1): continue
                x = round(cx + s * 4.4 * z) - round(2 * z) + i; out.put(x, FY - round(4 * z) + j - up * big, FOOT['r'][2 if j == 1 and i < 2 else 1 if j < 2 * z else 0], FOOT['ol'])
    st, y1, w = shape(cx, base - round(2 * z), (lambda v: 4 if v < .85 else 3.6, 6), 1.75 * z * (1 + sq), 2.15 * z * (1 - sq), STEM)
    cy = y1 + round(2.0 * z); cap, y0, w = shape(cx, cy, dome(8, 8.3, .74, .12), 1.72 * z * (1 + sq * .7), 1.82 * z * (1 - sq * .8), P); H = len(w)
    if face_: face(st, cx, cy + 1 + big, 1 + big, bl, STEM['ol'], '#ff9fb0', big)
    out.over(st); R = w[-3]
    ks = set(cap.p)
    for (x, y) in ks:
        e = H - round(2.4 * z) - round(1.2 * (1 - ((x + .5 - cx) / R) ** 2))              # under side with gills, curved like the rim
        if y - y0 >= e: cap.put(x, y, mix(P['r'][0], P['ol'], .35) if y - y0 == H - 1 else P['r'][0] if y - y0 == e or (x - cx) % 3 == 0 else P['r'][1], P['ol'])
    for s in (-1, 1):                                                       # white spots where the old one has them: two slanted, two at the rim, one low in the middle
        for u, v, a, b, sl in ((.36, .34, 2.6, 3.0, -.45), (.80, .66, 1.9, 2.2, .3)):
            X, Y = cx + s * R * u, y0 + H * v
            for (x, y) in ks:
                dy = (y + .5 - Y) / b / z; dx = (x + .5 - X + s * (y + .5 - Y) * sl) / a / z
                if abs(dx) ** 2.6 + abs(dy) ** 2.6 <= 1: cap.put(x, y, mix(P['r'][3], W, .45) if dy > .72 else SPOT[0] if dy > .4 or dx * s > .8 else SPOT[1], P['ol'])
    for (x, y) in ks:
        if (math.hypot((x + .5 - cx) / 9, (y + .5 - y0 - H * .68) / 6.5) <= 1) if big > 2 else (-2 * z <= x - cx < 2 * z and 0 <= y - y0 - round(H * .66) < 2 * z): cap.put(x, y, SPOT[1], P['ol'])
    out.over(cap)
    if big > 1 and face_: out.over(crown(cx, y0 + 1))
    return out.image()

MOSS = ['#5fa844', '#93d158']
ROCK = dict(r=['#5d5a6e', '#7d7a8a', '#a09a9f', '#c2b9b2', '#e0d6c6'], ol='#2e2a3c')
def rock(big):
    """Round river stone with a moss cap, 64x64, same foot anchor as the mobs."""
    P = ROCK; cv = Cv()
    parts = [(28, 11.5, 17), (41, 8, 10)] if big else [(32, 8.5, 9.5)]
    for cx, rx, h in parts: cv.over(blob(cx, FY, rx, h, P['r'], P['ol'], wide=.6))
    cx, rx, h = parts[0]
    for (x, y) in list(cv.p):
        u, v = (x + .5 - cx) / rx, (FY - y) / h
        if v > .80 - .10 * math.sin(x * 1.7) and u < .55: cv.put(x, y, MOSS[1 if v > .9 and u < 0 else 0], '#1d4028')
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
        lambda k: jelly(k, 'mint', LEAD), lambda k: jelly(k, 'straw', LEAD), lambda k: mush(k, 'red', LEAD), lambda k: mush(k, 'violet', LEAD)]
def row(m):
    fr = [m(k) for k in range(17)]; return fr + [melt(fr[16], i) for i in range(1, 6)]
def sheet():
    s = Image.new('RGBA', (C * 22, C * (len(MOBS) + 2)))
    for r, m in enumerate(MOBS):
        for k, im in enumerate(row(m)): s.paste(im, (k * C, r * C))
    for k in range(4): s.paste(spirit(k), (k * C, len(MOBS) * C)); s.paste(bear(k), (k * C, (len(MOBS) + 1) * C))
    return s
