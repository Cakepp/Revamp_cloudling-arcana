"""Extras worn on top of any outfit: hats, eyes, things on the face and on the back.
Each one is its own sheet: 28 columns x 4 rows of 64x64. Rows 0-1 go behind the hero (facing down-right, up-right), rows 2-3 in front.
They run through the same poses() as the hero, with everything but the extra left out, so they follow the head and body exactly."""
import math
import numpy as np
from PIL import Image
import hero, hero_act
from hero import ID, top, rgb
from hero_act import Pic, STEEL, GOLD
from hero_kit import KIT, H, S, R, lock, Kit

class Ghost(Pic):
    """Takes only what dress() hands over; arms, weapons and effects draw nothing."""
    def part(s, *a): pass
    arm = sword = staff = mace = bow = smear = star = part

EYE = rgb(hero.PAL['eye'][0]); LINE = rgb(hero.PAL['line'][0])
WHITE = R('#a9a6c4', '#d8d6e8', '#f4f3fb', '#ffffff'); PINK = R('#b84a78', '#e27a9f', '#f9aac0', '#ffd6de'); BLACK = R('#1f1b2b', '#353048', '#544c6c', '#7d739a')
STRAW = R('#a8743a', '#d6a552', '#f2cf7c', '#ffeab0'); LEAF = R('#3f8a42', '#6cc060', '#a5e88a', '#d6f8b2'); FUR = R('#a8522c', '#dc7c3c', '#f7a659', '#fff0d8'); BLUE = R('#2c5f9e', '#4f93d2', '#8cc8f2', '#d3f0ff')

class Acc:
    pic = Ghost
    def __init__(s, name, front): s.name, s.front, s.k = name, front, dict(w='fist', hat=KIT[name[5:]].get('hat') if name.startswith('head_') and name[5:] in KIT else None); s.weapon = 'fist'; s.k.update({k: v for k, v in KIT.get(name[5:], {}).items() if k in ('hem', 'shirt')})
    hold = lambda s, *a: None
    stow = shoulder = hair_behind = lambda s, *a: None
    tint = lambda s, im: im
    def dress(s, f, d):
        p = Pic(); t = top(f); s.f = f; s.open = f[t + 8, 36] == ID['eye', 0]
        getattr(s, s.name.split('_')[0])(p, t, d); return p.a
    # ---- on the head
    def head(s, p, t, d):
        if s.front: getattr(s, 'hat_' + s.name[5:])(p, t, d)
        elif hasattr(s, 'under_' + s.name[5:]): getattr(s, 'under_' + s.name[5:])(p, t, d)
    def dome(s, cx, y0, y1, rx, bend=0, pw=2.0, ramp=None):
        """Rounded cap from y0 (top) to y1."""
        r = ramp or s.k['hat']; px = {}
        for y in range(y0, y1 + 1):
            k = (y1 - y) / max(1, y1 - y0 + .6); w = rx * (1 - k ** pw) ** (1 / pw); c = cx + bend * k * k
            for x in range(64):
                if abs(x - c) <= w: v = (x - c) / rx * .8 - k * .5; px[x, y] = r[3 if v < -.62 else 2 if v < -.02 else 1 if v < .5 else 0]
        return px
    def brim(s, cx, cy, rx, ry, tilt=0):
        r = s.k['hat']; px = {}
        for y in range(64):
            for x in range(64):
                u, v = (x - cx) / rx, (y - cy - (x - cx) * tilt) / ry
                if u * u + v * v <= 1: px[x, y] = r[3 if v < -.2 and u < -.1 else 2 if v < .35 else 1]
        return px
    def band(s, px, y0, y1, c):
        for (x, y) in list(px):
            if y0 <= y <= y1: px[x, y] = c[0 if (x + 1, y) not in px or x > 37 else 1]
    def cone(s, p, t, bend, tip, c, d):
        px = {}; r = s.k['hat']; cx = 32.5 if not d else 31.5
        for y in range(t - 10, t + 4):
            k = (t + 3 - y) / 13; w = 7.6 * (1 - k) ** .85 + .8; q = cx + bend * k ** 2.2
            for x in range(64):
                if abs(x - q) <= w: v = (x - q) / w; px[x, y] = r[3 if v < -.6 else 2 if v < 0 else 1 if v < .62 else 0]
        s.band(px, t, t + 1, c); p.part(s.brim(cx, t + 4, 12.5, 2.7)); p.part(px)
        if tip: p.star(round(cx + bend), t - 9, 3)
    def hat_magician(s, p, t, d): s.cone(p, t, -5 if not d else 5, False, GOLD, d)
    def hat_summoner(s, p, t, d): s.cone(p, t, 6 if not d else -6, True, s.k['shirt'], d)
    def hat_swordman(s, p, t, d):
        cx = 32 if not d else 32; px = s.dome(cx, t - 2, t + 5, 8.6)
        for (x, y) in list(px):
            if y >= t + 4: px[x, y] = GOLD[1 if x < 37 else 0]
            elif x == cx + (1 if not d else 0): px[x, y] = s.k['hat'][3]
        p.part(px)
        W = ((25, -1) if not d else (39, 1)); wing = {}                               # little wing on the temple
        for i, row in enumerate(("...2", "..32", ".332", "3322", ".321", "..21")):
            for j, ch in enumerate(row):
                if ch != '.': wing[W[0] + W[1] * (3 - j) + (0 if d else 1), t - 2 + i] = R('#a9b4c8', '#d5dde8', '#eef3f7', '#ffffff')[int(ch)]
        p.part(wing)
    def hat_ranger(s, p, t, d):
        f = 1 if not d else -1; cx = 32
        fe = lock([(cx - 5 * f, t + 1), (cx - 10 * f, t - 3), (cx - 14 * f, t - 9)], [1.6, 1.8, .4])   # feather
        p.part({q: [rgb('#c04a3c'), rgb('#e4694c'), rgb('#ffa777')][H.index(c)] for q, c in fe.items()})
        px = s.dome(cx, t - 5, t + 2, 8.2, 2.5, 1.7); s.band(px, t + 1, t + 2, R('#5a3a26', '#8f6140')); p.part(px)
        b = {}
        for x in range(64):
            u = (x - 22) / 25
            if 0 <= u <= 1:
                y = t + 3 + round(1.8 * math.sin(u * 3.1) - (u > .85))
                for a in range(2 if .06 < u < .94 else 1): b[x, y + a] = s.k['hat'][2 if a == 0 and u < .7 else 1]
        p.part(b)
    def hood(s, p, t, d):
        a = np.array(hero.image(s.f)); r = s.k['hat']; px = {}
        for y in range(t, t + 12):
            for x in range(64):
                c = tuple(a[y, x, :3])
                if a[y, x, 3] and c in H and (d or y < t + 5 or x < 28 or x > 38): px[x, y] = r[min(3, H.index(c) + (1 if x < 31 and y < t + 7 else 0))]
        for q in s.dome(32, t - 2, t + 3, 7).items(): px.setdefault(*q)
        for b in range(4):                                                            # soft point at the back
            for e in range(4 - b): px[(24 - b if not d else 39 + b), t + 3 + e + b // 2] = r[1 if e else 2]
        p.part(px)
        if not d:
            for x in range(27, 39): p.a[t + 5 + (x > 36), x] = (*s.k['hem'], 255)
    def hat_rogue(s, p, t, d): s.hood(p, t, d)
    def hat_acolyte(s, p, t, d):
        px = s.dome(32, t - 5, t + 3, 7.8, 0, 2.6); s.band(px, t + 2, t + 3, GOLD); p.part(px)
        if not d:
            for x, y in ((34, -4), (34, -3), (34, -2), (34, -1), (34, 0), (33, -2), (35, -2), (32, -2), (36, -2)): p.a[t + y, x] = (*GOLD[1], 255)
    def ears(s, p, t, d, L, inner):
        """L = (root, tip) of the near ear on the left; the other one mirrors it a little smaller."""
        for k in (-1, 1):
            (ax, ay, ar), (bx, by, br) = L; X = lambda x: 32 + x * k
            q = lock([(X(ax), t + ay), (X(bx), t + by)], [ar, br]); p.part(q)
            if not d: p.part({z: inner for z in lock([(X(ax), t + ay), (X(ax * .3 + bx * .7), t + ay * .3 + by * .7)], [ar * .4, br * .3 + .3])}, None)
    def hat_cat(s, p, t, d): s.ears(p, t, d, ((6, 2.5, 3.3), (8, -4.5, .5)), PINK[2])
    def hat_rabbit(s, p, t, d):
        for k in (-1, 1):
            q = {z: WHITE[1 + min(2, H.index(c))] for z, c in lock([(32 + 4 * k, t + 2), (32 + 5 * k, t - 6), (32 + 7 * k, t - 9)], [2.4, 2.9, 1.3]).items()}; p.part(q)
            if not d: p.part({z: PINK[2] for z in lock([(32 + 4.4 * k, t - 1), (32 + 5.8 * k, t - 7)], [.9, .8])}, None)
    def hat_ribbon(s, p, t, d):
        cx = 26 if not d else 37
        for k in (-1, 1): p.part({(cx + k * i, t + 1 + j): S[3 if j < 0 else 2 if j < 1 else 1] for i in range(1, 6) for j in range(-3, 4) if abs(j) <= 1 + i * .5 and i + abs(j) < 8})
        p.part({(cx + i, t + 1 + j): S[2 if j < 1 else 1] for i in (0, 1) for j in (-1, 0, 1)})
    def hat_flower(s, p, t, d):
        for i, (x, y) in enumerate(((23, 6), (26, 4), (30, 2.6), (34, 2.6), (38, 4), (41, 6))):
            y = t + round(y); c = (PINK, WHITE, BLUE)[i % 3]; p.part({(x + a, y + b): LEAF[1] for a in (-2, 2) for b in (0, 1)}); p.part({(x + a, y + b): c[3 if a + b < 0 else 2] for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1), (0, 0), (-1, -1), (1, 1))}); p.a[y, x] = (*GOLD[1], 255)
    def hat_crown(s, p, t, d):
        q = {}
        for x in range(25, 39):
            for y in range(-5 + min((x - 25) % 4, (28 - x + 25) % 4 + 1) * 1, 2): q[x, t + y] = R('#8c582c', '#dea448', '#ffd76a', '#fff2b4')[3 if x < 28 else 2 if x < 34 else 1] if y < 1 else GOLD[0]
        p.part(q)
        for x, c in ((28, S[3]), (32, BLUE[2]), (36, S[3])): p.a[t - 1, x] = (*c, 255); p.a[t, x] = (*c, 255)
    def hat_beret(s, p, t, d):
        cx = 30 if not d else 34; q = {}
        for y in range(-5, 5):
            for x in range(64):
                u, v = (x - cx) / 11, (y + .3) / 4.8
                if u * u + v * v <= 1: q[x, t + y] = S[3 if u + v < -.9 else 2 if u + v < 0 else 1 if u + v < .8 else 0]
        q[cx, t - 6] = q[cx + 1, t - 7] = S[1]; p.part(q)
    def hat_straw(s, p, t, d):
        s.k['hat'] = STRAW; p.part(s.brim(32, t + 4, 14.5, 3.4)); q = s.dome(32, t - 5, t + 3, 8, 0, 2.6); s.band(q, t + 1, t + 2, [S[1], S[2]]); p.part(q)
    def hat_witch(s, p, t, d): s.k['hat'] = BLACK; s.cone(p, t, -6 if not d else 6, False, PINK[1:3], d)
    def hat_horns(s, p, t, d):
        for k in (-1, 1): p.part({z: R('#6e2434', '#a8384a', '#d8606a', '#f8a0a0')[H.index(c)] for z, c in lock([(32 + 6 * k, t + 2), (32 + 9 * k, t - 2), (32 + 8 * k, t - 7)], [2.2, 1.9, .4]).items()})
    def hat_halo(s, p, t, d):
        q = {}
        for x in range(64):
            for y in range(64):
                v = math.hypot((x - 31.5) / 8.5, (y - t + 6) / 2.8)
                if .72 <= v <= 1.12: q[x, y] = R('#e0a23a', '#ffd76a', '#fff2b4')[2 if y < t - 6 else 1 if x < 36 else 0]
        p.part(q, rgb('#b8762c'))
    def hat_phones(s, p, t, d):
        q = {}
        for x in range(64):
            for y in range(t - 4, t + 8):
                v = math.hypot((x - 31.5) / 10.6, (y - t - 7) / 9.6)
                if .86 <= v <= 1.04 and y < t + 7: q[x, y] = WHITE[3 if x < 32 else 2]
        p.part(q)
        for x in ((23, 41) if not d else (22, 40)): p.part({(x + a, t + 8 + b): PINK[3 if a + b < -1 else 2 if a + b < 2 else 1] for a in (-1, 0, 1) for b in range(-3, 4) if abs(a) + abs(b) < 4})
    def hat_sprout(s, p, t, d):
        p.part({(32, t - i): LEAF[0] for i in range(4)})
        for k in (-1, 1): p.part({z: LEAF[H.index(c)] for z, c in lock([(32 + k, t - 3), (32 + 4.5 * k, t - 6), (32 + 8 * k, t - 5)], [.8, 2.4, .5]).items()})
    # ---- eyes and face, only seen from the front
    def eyes(s, p, t, d):
        if d or not s.front or not s.open: return
        n = s.name[5:]; sk = [rgb(c) for c in hero.PAL['skin']]
        def px(x, y, c): p.a[t + y, x] = (*c, 255)
        if n == 'big':
            for x, y in ((33, 8), (36, 7)): px(x, y, LINE); px(x, y + 1, EYE); px(x, y + 2, EYE); px(x + (0 if x == 36 else 0), y, LINE); px(x - 1 if x == 33 else x + 1, y, LINE)
        if n == 'lash':
            for x, y, k in ((33, 8, -1), (36, 7, 1)): px(x, y, LINE); px(x, y + 1, EYE); px(x + k, y - 1 if k < 0 else y - 1, LINE); px(x + k, y, LINE)
        if n == 'happy':
            for x, y in ((33, 8), (36, 7)): px(x, y, LINE); px(x, y + 1, sk[2]); px(x - 1, y + 1, LINE); px(x + 1, y + 1, LINE) if x == 33 else px(x + 1, y + 1, LINE)
        if n == 'cool':
            for x, y in ((33, 8), (36, 7)): px(x, y, LINE); px(x, y + 1, EYE); px(x - 1, y, LINE) if x == 33 else px(x + 1, y, LINE)
            px(34, 7, LINE); px(35, 7, LINE)
    def face(s, p, t, d):
        if not s.front: return
        n = s.name[5:]
        def px(q, c):
            for x, y in q: p.a[t + y, x] = (*c, 255)
        if n == 'blindfold' or n == 'patch':
            if n == 'patch' and not d: px([(x, y) for x in range(31, 35) for y in range(8, 11) if (x, y) not in ((31, 10), (34, 10))], BLACK[0]); px([(30, 7), (29, 6), (28, 5), (35, 7), (36, 6), (37, 5), (38, 5)], BLACK[1])
            return
        if d: return
        if n == 'glasses':
            px([(32, 7), (33, 7), (34, 7), (32, 10), (33, 11), (34, 10), (31, 8), (31, 9), (34, 8), (34, 9), (35, 8), (36, 6), (37, 6), (38, 7), (38, 8), (37, 9), (36, 9), (30, 8), (29, 8)], rgb('#7a3b2e')); px([(32, 8), (37, 7)], WHITE[3])
        if n == 'shades': px([(x, y) for x in range(31, 35) for y in (8, 9, 10) if (x, y) != (31, 10)] + [(x, y) for x in range(35, 39) for y in (7, 8, 9) if (x, y) != (38, 9)] + [(30, 8), (29, 8)], BLACK[0]); px([(32, 8), (33, 9), (36, 7), (37, 8)], BLUE[1])
        if n == 'blush': px([(31, 10), (32, 10), (31, 11), (37, 9), (36, 10), (37, 10)], rgb('#f08f8a'))
        if n == 'freckles': px([(31, 10), (33, 11), (35, 10), (37, 10)], rgb('#cf8a68'))
        if n == 'bandage': px([(34, 9), (35, 9), (34, 10), (35, 10)], rgb('#f3e6c6')); px([(35, 10)], rgb('#d8b48a'))
        if n == 'mask': px([(x, y) for x in range(31, 38) for y in (10, 11) if not (y == 11 and x > 36)], WHITE[2]); px([(30, 10), (29, 9), (33, 11), (34, 11), (35, 11)], WHITE[1])
    # ---- on the back: behind the hero from the front, in front of the hero from behind
    def back(s, p, t, d):
        if s.front != bool(d): return
        getattr(s, 'back_' + s.name[5:])(p, t, d, (lambda x: x) if not d else (lambda x: 63 - x))
    def feathers(s, p, t, X, c, spread, skin=None):
        for k, L in ((-1, 1), (1, .8)):
            for i, (a, n) in enumerate(spread): x, y = math.cos(math.radians(a)) * n * L, -math.sin(math.radians(a)) * n * L; p.part({z: c[H.index(v)] for z, v in lock([(X(31 + 2 * k), t + 18), (X(31 + 2 * k + k * x * .6), t + 18 + y * .75), (X(31 + 2 * k + k * x), t + 18 + y)], [2, 2.9, .8]).items()})
    def back_angel(s, p, t, d, X): s.feathers(p, t, X, WHITE, [(-38, 14), (-12, 18), (14, 20), (38, 20)])
    def back_fairy(s, p, t, d, X):
        for k, L in ((-1, 1), (1, .85)):
            for ax, ay, rx, ry in ((11, 11, 8.5, 6.5), (9, 23, 6, 5)):
                cx, cy = X(31 + k * ax * L), t + ay; q = {}
                for y in range(64):
                    for x in range(64):
                        v = math.hypot((x - cx) / rx, (y - cy) / ry)
                        if v <= 1: q[x, y] = BLUE[3 if v < .45 else 2] if (x + y) % 5 or v < .3 else WHITE[3]
                p.part(q, BLUE[0])
    def back_bat(s, p, t, d, X):
        for k, L in ((-1, 1), (1, .8)):
            q = {}
            for i in range(round(19 * L)):
                a = 6 + 5 * math.sin(i / 19 * 3.1) ; b = 17 + 5 * abs(math.sin(i * .52)) - i * .35
                for y in range(round(a - i * .25), round(b)): q[round(X(31 + k * (2 + i))), t + y] = BLACK[2 if y < a + 2 else 1] if i % 6 else BLACK[3]
            p.part(q)
    def back_cape(s, p, t, d, X):
        q = {}
        for y in range(t + 14, t + 36):
            v = (y - t - 14) / 22; a, b = (25 - 4 * v, 39 + 1 * v) if not d else (24 - 2 * v, 40 + 4 * v)
            for x in range(round(a), round(b) + 1):
                if y > t + 33 and (x + y) % 5 == 0: continue
                q[x, y] = S[3 if y < t + 16 else 2 if (x - a) % 7 < 3 and x < b - 4 else 1 if (x - a) % 7 < 5 else 0]
        p.part(q)
        for x in range(round(24 - 2 * .9) if d else 21, 45 if d else 41): 
            if (x, t + 32) in q: p.a[t + 32, x] = (*GOLD[1], 255)
    def back_bag(s, p, t, d, X):
        cx = 24 if not d else 33; q = {}
        for y in range(-7, 8):
            for x in range(-7, 8):
                if abs(x / 7) ** 3 + abs(y / 7) ** 3 <= 1: q[cx + x, t + 21 + y] = R('#6b3b2c', '#96543a', '#c87b4d', '#e8a870')[3 if x + y < -7 else 2 if x + y < 3 else 1]
        p.part(q)
        for x in range(-4, 5): p.a[t + 21, cx + x] = (*rgb('#6b3b2c'), 255); p.a[t + 26, cx + x] = (*rgb('#6b3b2c'), 255)
        for x in (-1, 0): p.a[t + 22, cx + x] = (*GOLD[1], 255)
        p.part({(cx + x, t + 13 + y): PINK[2 if y < 1 else 1] for x in range(-5, 6) for y in (-1, 0, 1)})
    def tail(s, p, pts, rs, c, tip):
        L = lock(pts, rs); (tx, ty) = pts[-1]; p.part({z: (tip[min(3, H.index(v) + 1)] if math.hypot(z[0] - tx, z[1] - ty) < 5.5 else c[H.index(v)]) for z, v in L.items()})
    def back_fox(s, p, t, d, X): s.tail(p, [(X(30), t + 29), (X(23), t + 31), (X(17), t + 25), (X(17), t + 17)], [1.8, 3.4, 4.4, 1], FUR[:3] + FUR[2:3], WHITE)
    def back_cat(s, p, t, d, X): s.tail(p, [(X(30), t + 29), (X(23), t + 33), (X(18), t + 29), (X(20), t + 22)], [1.4, 1.6, 1.7, 1.4], H, H)
    def back_balloon(s, p, t, d, X):
        cx, cy = X(20), t - 1
        for y in range(cy + 7, t + 24): p.a[y, round(cx + (X(26) - cx) * ((y - cy - 7) / (t + 17 - cy)) ** 2)] = (*WHITE[1], 255)
        p.part({(x, y): S[3 if (x - cx) + (y - cy) < -5 else 2 if (x - cx) + (y - cy) < 3 else 1] for y in range(max(1, cy - 7), cy + 7) for x in range(64) if math.hypot((x - cx) / 6, (y - cy) / 6.8) <= 1}); p.part({(cx, cy + 7): S[1]})

HEAD = ['cat', 'rabbit', 'ribbon', 'flower', 'crown', 'beret', 'straw', 'witch', 'phones', 'horns', 'halo', 'sprout']
EYES = ['big', 'lash', 'happy', 'cool']; FACE = ['blush', 'freckles', 'glasses', 'shades', 'patch', 'bandage', 'mask']; BACK = ['cape', 'angel', 'fairy', 'bat', 'bag', 'fox', 'cat', 'balloon']
ALL = ['head_' + j for j in list(KIT)[1:]] + ['head_' + h for h in HEAD] + ['eyes_' + e for e in EYES] + ['face_' + e for e in FACE] + ['back_' + b for b in BACK]
def sheet(name):
    s = Image.new('RGBA', (64 * 28, 256))
    for front in (0, 1):
        for d in (0, 1):
            for i, im in enumerate(hero_act.poses(d, Acc(name, bool(front)))): s.paste(im, (i * 64, (front * 2 + d) * 64))
    return s
