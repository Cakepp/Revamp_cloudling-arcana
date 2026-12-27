"""Fighting poses for the hero, built from layers: legs (from the walk) + torso + head + drawn arms + weapon.
One sheet = 28 columns x 2 rows of 64x64 cells, foot (32, 53). Row 0 faces down-right, row 1 up-right.
0-7 walk, 8 breathe, 9 blink, 10 stand, 11-16 basic attack, 17-22 cast, 23-24 hurt, 25-27 fall.
Clothes, hair and weapons come from hero_kit.Kit; hats, wings and the like are separate sheets drawn by hero_acc.py with the same poses."""
import math
import numpy as np
from PIL import Image
import hero
from hero import ID, NAMES, HEAD_H, load, fix_heads, top, mat, blink, back, rear, rear_walk

STEEL = [(72, 78, 104), (142, 154, 178), (206, 217, 226), (255, 255, 255)]
GOLD = [(140, 88, 44), (222, 172, 82)]
WOOD = [(104, 62, 40), (166, 106, 62), (222, 178, 122)]
MACE = [(150, 104, 48), (226, 178, 84), (255, 232, 158)]
SMEAR = [(255, 255, 255, 255), (255, 238, 196, 255), (244, 190, 140, 255)]
GLOW = [(255, 255, 255, 255), (255, 232, 140, 255), (255, 168, 92, 255), (214, 92, 84, 255)]
LINE = ID['line', 0]
cr = lambda i: ID['cream', i]

def base(src):
    """Body without arms. src = walk frame that gives the legs."""
    f = src.copy(); m = mat(f); t = top(f)
    keep = np.zeros_like(f, bool); keep[:t + HEAD_H] = True
    for y in range(t + HEAD_H, t + 21): keep[y] = (m[y] == 'scarf') & (np.arange(64) < 38) & (np.arange(64) > 26)
    g = np.where(keep, f, -1); g[t + 31:] = f[t + 31:]           # head, scarf, legs
    def put(x, y, v):
        if not (y < t + 21 and keep[y, x] and g[y, x] >= 0): g[y, x] = v
    for y in range(t + 15, t + 25):                              # jacket
        r = y - t - 15; a, b = (28 if r < 2 else 27), (37 if r < 1 else 38)
        for x in range(a, b + 1):
            if x in (a, b): v = LINE
            elif 32 <= x <= 34 and r > 2: v = ID['shirt', 1 if x < 34 else 0]
            elif x in (31, 35): v = cr(1) if r > 2 else cr(2)
            elif x == a + 1: v = cr(3) if r < 5 else cr(2)
            elif x > 35: v = cr(1) if x == b - 1 or r > 6 else cr(2)
            else: v = cr(2)
            put(x, y, v)
    for i in range(8): put(35 - i, t + 17 + i, ID['bag', 1 if i % 3 else 2])          # strap
    for y in range(t + 12, t + 17):                              # nothing see-through between chin and scarf
        for x in range(28, 37):
            if g[y, x] < 0: g[y, x] = ID['scarf', 0]
    for y in range(t + 25, t + 31):                              # skirt
        r = y - t - 25; a, b = 27 - (r > 1), 38 + (r > 1)
        for x in range(a, b + 1):
            g[y, x] = LINE if x in (a, b) or r == 5 else ID['skirt', (1, 1, 2, 0)[(x + (x > 33)) % 4] if r else 0]
    for y, row in enumerate(("NMMMN", "MMMNN", "nNNNn", "nnnnn")):                   # bag on the hip
        for x, c in enumerate(row): g[t + 24 + y, 25 + x] = ID['bag', 'nNM'.index(c)]
    for x in range(25, 30): g[t + 23, x] = LINE; g[t + 28, x] = LINE
    for y in range(4): g[t + 24 + y, 24] = LINE
    return g

def hurtface(f):
    f = blink(f); t = top(f)
    for x, y in ((33, 8), (34, 9), (33, 10), (37, 8), (36, 9), (37, 10)): f[t + y, x] = ID['shoe', 0]
    for x, y in ((34, 8), (34, 10), (33, 9), (36, 10), (37, 9), (36, 8)): f[t + y, x] = ID['skin', 2]
    return f

class Pic:
    """RGBA picture you can stack parts on. Every part brings its own 1px outline."""
    def __init__(s): s.a = np.zeros((64, 64, 4), np.uint8)
    def body(s, a, dx=0, dy=0):
        y, x = np.nonzero(a[..., 3]); Y, X = y + dy, x + dx
        ok = (X >= 0) & (X < 64) & (Y >= 0) & (Y < 64); s.a[Y[ok], X[ok]] = a[y[ok], x[ok]]
    def part(s, px, line=hero.rgb(hero.PAL['line'][0])):
        for (x, y) in list(px):
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = (x + a, y + b)
                if line and q not in px and 0 <= q[0] < 64 and 0 <= q[1] < 64: s.a[q[1], q[0]] = (*line, 255)
        for (x, y), c in px.items():
            if 0 <= x < 64 and 0 <= y < 64: s.a[y, x] = c if len(c) == 4 else (*c, 255)
    def arm(s, pts, far=False):
        """Sleeve through shoulder, elbow and wrist, then a hand."""
        px = {}; C = lambda i: hero.rgb(hero.PAL['cream'][i]); K = lambda i: hero.rgb(hero.PAL['skin'][i])
        (hx, hy) = pts[-1]
        for y in range(64):
            for x in range(64):
                best = 9; side = 0
                for (ax, ay), (bx, by) in zip(pts, pts[1:]):
                    vx, vy = bx - ax, by - ay; L = vx * vx + vy * vy or 1
                    k = max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / L)); d = math.hypot(x - ax - k * vx, y - ay - k * vy)
                    if d < best: best = d; side = (x - ax - k * vx) * .6 + (y - ay - k * vy) * .8
                if best <= 2.15: px[x, y] = C((1 if side > .4 else 2) - far) if side > -1.1 else C(3 - far)
                if math.hypot(x - hx, y - hy) <= 1.6: px[x, y] = K(1 if x + y > hx + hy + .5 or far else 2)
        hero.nubs(px); s.part(px)
    def sword(s, hand, deg, L=17):
        px = {}; c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg)); hx, hy = hand
        for y in range(64):
            for x in range(64):
                u = (x - hx) * c + (y - hy) * n; v = -(x - hx) * n + (y - hy) * c
                if 3 <= u <= L and abs(v) <= (1.3 if u < L - 2 else .7): px[x, y] = STEEL[2 if v < -.35 else 3 if v < .45 and u < L - 1 else 1]
                elif 1.6 <= u < 3 and abs(v) <= 2.9: px[x, y] = GOLD[1 if v < .6 else 0]
                elif -2.4 <= u < 1.6 and abs(v) <= .8: px[x, y] = hero.rgb(hero.PAL['bag'][0])
        s.part(px)
    def staff(s, hand, deg, up=15, down=13, orb=None):
        """Long wooden staff held at `hand`; `orb` = 3 colours of the stone on top."""
        c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg)); hx, hy = hand; px = {}
        for y in range(64):
            for x in range(64):
                u = (x - hx) * c + (y - hy) * n; v = -(x - hx) * n + (y - hy) * c
                if -down <= u <= up and abs(v) <= .95: px[x, y] = WOOD[1 if v < .3 else 0]
                elif up - 1 <= u <= up + 2 and abs(v) <= 2.6: px[x, y] = GOLD[1 if v < .6 else 0]
        s.part(px); ox, oy = round(hx + c * (up + 3)), round(hy + n * (up + 3)); q = {}
        for y in range(-3, 4):
            for x in range(-3, 4):
                if x * x + y * y <= 9.5: q[ox + x, oy + y] = orb[2 if x + y < -2 else 1 if x + y < 2 else 0]
        q[ox - 1, oy - 1] = (255, 255, 255); s.part(q)
    def mace(s, hand, deg, L=13):
        c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg)); hx, hy = hand; px = {}
        for y in range(64):
            for x in range(64):
                u = (x - hx) * c + (y - hy) * n; v = -(x - hx) * n + (y - hy) * c
                if -2.4 <= u <= L and abs(v) <= .95: px[x, y] = WOOD[1 if v < .3 else 0]
        s.part(px); ox, oy = hx + c * L, hy + n * L; q = {}
        for y in range(64):
            for x in range(64):
                r = math.hypot(x - ox, y - oy); a = math.degrees(math.atan2(y - oy, x - ox)) - deg
                if r <= 3.4 or (r <= 4.7 and (a % 60 < 22 or a % 60 > 38)): q[x, y] = MACE[2 if x + y < ox + oy - 3 else 1 if x + y < ox + oy + 2 else 0]
        s.part(q)
    def bow(s, grip, deg, pull=None, R=13):
        """Bow whose belly points to `deg`; `pull` = where the string hand is (None = at rest)."""
        c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg)); gx, gy = grip; px = {}
        ends = []
        for k in range(-60, 61):
            a = k / 60 * 1.12; bend = (1 - math.cos(a)) * R * .95; w = math.sin(a) * R
            x, y = gx - c * bend - n * w, gy - n * bend + c * w; px[round(x), round(y)] = WOOD[1 if abs(k) < 48 else 0]
            if abs(k) < 40: px[round(x - c * .9), round(y - n * .9)] = WOOD[0]
            if abs(k) == 60: ends.append((x, y))
        for k in (-1, 0, 1): px[round(gx - n * k), round(gy + c * k)] = GOLD[1]
        s.part(px)
        mid = pull or ((ends[0][0] + ends[1][0]) / 2, (ends[0][1] + ends[1][1]) / 2)
        for ex, ey in ends:
            m = int(max(abs(ex - mid[0]), abs(ey - mid[1]))) or 1
            for k in range(m + 1):
                x, y = round(ex + (mid[0] - ex) * k / m), round(ey + (mid[1] - ey) * k / m)
                if (x, y) not in px and 0 <= x < 64 and 0 <= y < 64: s.a[y, x] = (244, 239, 230, 255)
        if pull:                                                                  # arrow
            m = int(math.hypot(gx - mid[0], gy - mid[1])) + 5; q = {}
            for k in range(m): q[round(mid[0] + c * k), round(mid[1] + n * k)] = STEEL[3] if k > m - 4 else WOOD[2]
            s.part(q)
    def smear(s, c, a0, a1, r0, r1, flat=.8):
        """Crescent left by the blade: thick and white at the front, thin and warm at the back."""
        px = {}
        for y in range(64):
            for x in range(64):
                dx, dy = x - c[0], (y - c[1]) / flat; r = math.hypot(dx, dy); a = math.degrees(math.atan2(dy, dx))
                for q in (a, a + 360, a - 360):
                    if min(a0, a1) <= q <= max(a0, a1):
                        k = (q - a0) / (a1 - a0); inner = r1 - (r1 - r0) * k ** .8
                        if inner <= r <= r1: px[x, y] = SMEAR[0 if k > .55 and r > inner + 1 else 1 if k > .3 else 2]
        s.part(px, None)
    def star(s, x0, y0, r):
        px = {}
        for y in range(64):
            for x in range(64):
                dx, dy = abs(x - x0), abs(y - y0); d = dx + dy + min(dx, dy) * 1.2
                if d <= r: px[x, y] = GLOW[0 if d < r * .35 else 1 if d < r * .7 else 2]
        s.part(px, GLOW[3][:3])


def poses(d, kit):
    """d = 0 facing down-right, 1 facing up-right. Returns columns 0-27."""
    fr = fix_heads(load()); s0 = fr[6]; st, wide = base(s0), base(fr[4]); face = hurtface(st); out = []
    N = (29, 28) if not d else (34, 28); F = (36, 27) if not d else (27, 27)      # near and far shoulder
    if d:
        bk = back(st); st = rear(bk, (2, 0, 0), (-1.6, 0, 0)); wide = rear(bk, (5, 0, 0), (-5, 0, .2)); face = st
        for k, f in enumerate(rear_walk(bk) + [hero.idle(st), st, st]):              # arms swing against the legs
            b = top(f) - top(bk); w = math.cos(k / 4 * math.pi) if k < 8 else .25; m = lambda p, q: (p[0] + (q[0] - p[0]) * (w + 1) / 2, p[1] + b + (q[1] - p[1]) * (w + 1) / 2)
            p = kit.pic(); kit.hair_behind(p, f, d); p.arm([(F[0], F[1] + b), m((23, 32), (25, 32)), m((20.5, 36.5), (28, 35))], True)
            p.body(kit.dress(f, d)); kit.stow(p, d); p.arm([(36, 28 + b), m((40, 32.5), (37.5, 34)), m((42.5, 35.5), (36, 39))]); kit.shoulder(p, (36, 28 + b)); out.append(Image.fromarray(p.a))
    else:
        for f in fr + [hero.idle(s0), blink(s0), s0]:
            p = kit.pic(); kit.stow(p, d); kit.hair_behind(p, f, d); p.body(kit.dress(f, d)); out.append(Image.fromarray(p.a))
    def pic(body, near, far, held=None, behind=False, dx=0, dy=0, smear=None, star=None, armback=False, stow=False, late=None):
        """held = function(pic) drawing the weapon; behind = weapon is behind the body."""
        p = kit.pic(); o = lambda q: (q[0] + dx, q[1] + dy)
        if stow and not d: kit.stow(p, d)
        kit.hair_behind(p, body, d, dx, dy)
        if held and behind: held(p)
        if armback: p.arm([o(N)] + near)
        if d == 1 and held and not behind: held(p)
        if not d or far[-1][1] < 26: p.arm([o(F)] + far, True)
        p.body(kit.dress(body, d), dx, dy)
        if stow and d: kit.stow(p, d)
        if d and far[-1][1] >= 26: p.arm([o(F)] + far, True)
        if smear: p.smear(*smear)
        if held and not behind and d == 0: held(p)
        if not armback: p.arm([o(N)] + near); kit.shoulder(p, o(N))
        if late: late(p)
        if star: p.star(*star)
        out.append(Image.fromarray(p.a))
    w = kit.weapon; hold = kit.hold
    # ---- basic attack, 6 frames
    if w in ('sword', 'dagger', 'mace'):
        g = {'sword': 0, 'dagger': -6, 'mace': -2}[w]                                # shorter weapon, smaller arc
        if d == 0:
            pic(st, [(24, 27), (22, 21)], [(40, 31), (42, 35)], hold((22, 21), -115), True, dx=-1)
            pic(st, [(24, 24), (25, 17)], [(40, 31), (43, 33)], hold((25, 17), -80), True, armback=True)
            pic(wide, [(35, 32), (42, 34)], [(39, 31), (36, 35)], hold((42, 34), 22), dx=2, smear=((32, 27), -95, 40, 17, 28 + g))
            pic(wide, [(33, 33), (38, 38)], [(39, 31), (41, 35)], hold((38, 38), 62), dx=2, smear=((32, 27), -20, 78, 22 + g, 28 + g))
            pic(wide, [(33, 33), (37, 38)], [(39, 31), (41, 35)], hold((37, 38), 68), dx=2)
            pic(st, [(28, 34), (30, 39)], [(39, 31), (40, 36)], hold((30, 39), 80))
        else:
            pic(st, [(39, 31), (40, 36)], [(23, 31), (21, 35)], hold((40, 36), 60), True)
            pic(st, [(41, 29), (45, 33)], [(23, 31), (21, 35)], hold((45, 33), 30), True)
            pic(wide, [(40, 25), (45, 20)], [(23, 31), (22, 35)], hold((45, 20), -42), dx=1, smear=((33, 27), 55, -62, 18, 27 + g))
            pic(wide, [(40, 25), (42, 20)], [(23, 31), (22, 35)], hold((42, 20), -72), True, dx=1, smear=((33, 27), 0, -80, 22 + g, 27 + g))
            pic(wide, [(40, 25), (41, 21)], [(23, 31), (22, 35)], hold((41, 21), -78), True, dx=1)
            pic(st, [(39, 31), (40, 36)], [(23, 31), (22, 36)], hold((40, 36), 55), True)
    elif w == 'staff':
        if d == 0:
            pic(st, [(27, 34), (32, 36)], [(39, 32), (40, 36)], hold((32, 36), -90))
            pic(st, [(24, 26), (26, 20)], [(40, 30), (43, 33)], hold((26, 20), -100, 9), True, dx=-1, armback=True)
            pic(wide, [(35, 31), (42, 31)], [(40, 31), (43, 34)], hold((42, 31), -38), dx=2)
            pic(wide, [(35, 31), (43, 32)], [(40, 31), (43, 34)], hold((43, 32), -30), dx=2, star=(58, 23, 5))
            pic(wide, [(35, 31), (43, 32)], [(40, 31), (43, 34)], hold((43, 32), -30), dx=2)
            pic(st, [(27, 34), (32, 36)], [(39, 32), (40, 36)], hold((32, 36), -90))
        else:
            pic(st, [(39, 31), (41, 34)], [(23, 31), (21, 35)], hold((41, 34), -88), True)
            pic(st, [(41, 27), (42, 21)], [(23, 31), (21, 35)], hold((42, 21), -95, 9), True, armback=True)
            pic(wide, [(40, 26), (45, 23)], [(23, 31), (21, 35)], hold((45, 23), -58, 12), True, dx=1)
            pic(wide, [(40, 26), (46, 23)], [(23, 31), (21, 35)], hold((46, 23), -52, 12), True, dx=1, star=(55, 11, 5))
            pic(wide, [(40, 26), (46, 23)], [(23, 31), (21, 35)], hold((46, 23), -52, 12), True, dx=1)
            pic(st, [(39, 31), (41, 34)], [(23, 31), (21, 35)], hold((41, 34), -88), True)
    elif w == 'bow':
        if d == 0:
            B = (46, 30); A = 16; b = lambda pull=None: (lambda p: p.bow(B, A, pull))
            pic(st, [(28, 34), (34, 33)], [(41, 30), (44, 31)], late=b())
            pic(wide, [(29, 33), (37, 29)], [(41, 29), (45, 30)], dx=0, late=b((38, 28)))
            pic(wide, [(24, 29), (31, 27)], [(41, 29), (45, 30)], dx=0, late=b((32, 26)))
            pic(wide, [(22, 28), (25, 25)], [(41, 29), (45, 30)], dx=-1, late=b())
            pic(wide, [(22, 28), (25, 25)], [(41, 29), (45, 30)], dx=0, late=b())
            pic(st, [(28, 34), (30, 38)], [(41, 31), (44, 33)], late=lambda p: p.bow((46, 32), 16))
        else:
            B = (47, 24); A = -28; b = lambda pull=None: (lambda p: p.bow(B, A, pull))
            pic(st, [(39, 31), (43, 29)], [(24, 31), (22, 35)], b(), True)
            pic(wide, [(40, 27), (45, 25)], [(26, 29), (38, 28)], b((38, 29)), True)
            pic(wide, [(40, 27), (45, 25)], [(23, 29), (24, 26)], b((33, 31)), True)
            pic(wide, [(40, 27), (45, 25)], [(22, 29), (20, 26)], b(), True, dx=-1)
            pic(wide, [(40, 27), (45, 25)], [(22, 29), (20, 26)], b(), True)
            pic(st, [(39, 31), (43, 30)], [(24, 31), (22, 35)], b(), True)
    else:                                                                             # bare fists
        if d == 0:
            pic(st, [(26, 33), (31, 31)], [(40, 30), (41, 27)])
            pic(st, [(22, 29), (24, 33)], [(40, 29), (43, 27)], dx=-1)
            pic(wide, [(36, 30), (46, 31)], [(39, 31), (38, 34)], dx=2, star=(50, 31, 5))
            pic(wide, [(36, 30), (46, 31)], [(39, 31), (38, 34)], dx=2)
            pic(wide, [(33, 33), (38, 33)], [(39, 31), (40, 33)], dx=1)
            pic(st, [(26, 33), (31, 32)], [(40, 30), (41, 28)])
        else:
            pic(st, [(39, 31), (42, 27)], [(23, 30), (22, 27)])
            pic(st, [(42, 31), (43, 35)], [(22, 29), (21, 25)], dx=-1)
            pic(wide, [(41, 25), (47, 19)], [(23, 31), (24, 34)], dx=1, star=(50, 16, 5))
            pic(wide, [(41, 25), (47, 19)], [(23, 31), (24, 34)], dx=1)
            pic(wide, [(40, 28), (43, 24)], [(23, 31), (24, 34)], dx=1)
            pic(st, [(39, 31), (42, 28)], [(23, 30), (22, 28)])
    # ---- cast, 6 frames (staff in hand; anything else rides on the back)
    sf = w == 'staff'; kw = dict(stow=not sf)
    if d == 0:
        h = (lambda q, a, u=15: dict(held=hold(q, a, u))) if sf else (lambda *a: {})
        pic(st, [(29, 34), (34, 34)], [(38, 32), (37, 35)], star=(34, 16, 3) if sf else (36, 33, 3), **h((34, 34), -90), **kw)
        pic(st, [(23, 25), (21, 17)], [(42, 24), (44, 16)], star=(20, 7, 4) if sf else (32, 6, 4), armback=True, behind=True, **h((21, 17), -92, 6), **kw)
        pic(st, [(23, 24), (22, 15)], [(42, 23), (43, 14)], star=(21, 7, 6) if sf else (32, 5, 6), armback=True, behind=True, **h((22, 15), -92, 5), **kw)
        pic(wide, [(36, 30), (44, 30)], [(40, 30), (45, 28)], star=(53, 14, 6) if sf else (52, 27, 6), dx=2, **h((44, 30), -60), **kw)
        pic(wide, [(36, 30), (44, 31)], [(40, 30), (44, 29)], dx=2, **h((44, 31), -60), **kw)
        pic(st, [(28, 34), (29, 39)], [(39, 32), (40, 37)], **h((29, 39), -90, 18), **kw)
        pic(face, [(22, 30), (18, 27)], [(41, 28), (45, 25)], dx=-2, stow=True)
        pic(face, [(24, 33), (22, 37)], [(40, 31), (43, 34)], dx=-1, stow=True)
    else:
        h = (lambda q, a, u=15: dict(held=hold(q, a, u), behind=True)) if sf else (lambda *a: {})
        pic(st, [(38, 32), (41, 33)], [(24, 32), (25, 35)], star=(42, 15, 3) if sf else (43, 29, 3), **h((41, 33), -88), **kw)
        pic(st, [(41, 25), (43, 17)], [(22, 24), (20, 16)], star=(43, 8, 4) if sf else (32, 6, 4), armback=True, **h((43, 17), -88, 6), **kw)
        pic(st, [(41, 24), (42, 15)], [(22, 23), (21, 14)], star=(43, 7, 6) if sf else (32, 5, 6), armback=True, **h((42, 15), -88, 5), **kw)
        pic(wide, [(40, 24), (46, 19)], [(24, 31), (23, 35)], star=(52, 10, 6) if sf else (52, 13, 6), dx=1, **h((46, 20), -60, 9), **kw)
        pic(wide, [(40, 24), (46, 20)], [(24, 31), (23, 35)], dx=1, **h((46, 20), -60, 9), **kw)
        pic(st, [(38, 32), (39, 38)], [(24, 32), (23, 37)], **h((41, 36), -88), **kw)
        pic(st, [(42, 30), (46, 27)], [(22, 28), (18, 25)], dx=-2, stow=True)
        pic(st, [(39, 33), (41, 37)], [(23, 31), (21, 34)], dx=-1, stow=True)
    # ---- fall: buckle, kneel, lie down
    k = np.zeros_like(np.array(out[-1])); k[9:53] = np.array(out[-1])[:44]
    q = kit.pic(); q.a = k; sh = [hero.rgb(c) for c in hero.PAL['shoe']]; so = [hero.rgb(c) for c in hero.PAL['sock']]; sg = 1 if d else -1
    for cx in (28, 34):                                                               # folded legs, shoes pointing back
        px = {(cx + sg * a, 51 + b): (so[1] if a < 2 else sh[1 if b < 1 else 0]) for a in range(-2, 6) for b in range(3) if not (a == 5 and b == 0)}
        q.part(px)
    n = len(out); pic(blink(st) if not d else st, [(24, 33), (22, 37)], [(40, 31), (42, 36)]); lay = np.array(out.pop())
    lie = np.array(Image.fromarray(lay).rotate(90))                                   # exact quarter turn: no blur
    ys, xs = np.nonzero(np.array(hero.image(st).rotate(90))[..., 3]); lie = np.roll(lie, (54 - ys.max(), 32 - (xs.min() + xs.max()) // 2), (0, 1))
    out += [out[-1], Image.fromarray(q.a), Image.fromarray(lie)]
    return [kit.tint(im) for im in out]

def sheet(kit):
    s = Image.new('RGBA', (64 * 28, 128))
    for d in (0, 1):
        for i, im in enumerate(poses(d, kit)): s.paste(im, (i * 64, d * 64))
    return s
