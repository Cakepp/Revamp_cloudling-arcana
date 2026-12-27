"""What the hero wears: 7 outfits (novice + 6 first classes), 4 hair styles, skirt or shorts.
Hair, skin and scarf keep the base palette (hero.PAL) in every sheet, so the game can recolour them by exact colour."""
import math
import numpy as np
from PIL import Image
import hero
from hero import ID, top, mat, rgb
from hero_act import Pic, STEEL, GOLD

R = lambda *a: [rgb(c) for c in a]
# jacket (4 tones, dark -> light), skirt (3), shirt (2), hem colour, hat ramp, staff stone
KIT = {
 'novice':   dict(w='fist'),
 'swordman': dict(w='sword', cream=R('#4d5a7c', '#7888aa', '#aebcd3', '#e2eaf2'), skirt=R('#2b2740', '#454064', '#5f5a86'), shirt=R('#6a4a3c', '#96705a'), hem=GOLD[1], hat=R('#5a678a', '#8c9bb8', '#c3cfde', '#f2f7fa')),
 'magician': dict(w='staff', cream=R('#2c3f7e', '#4666b4', '#6f97dd', '#a9caf6'), skirt=R('#262b57', '#38427f', '#5264a8'), shirt=R('#c9b28c', '#f3e6c6'), hem=GOLD[1], hat=R('#283570', '#3f58a6', '#5f82cf', '#96b8f0'), orb=R('#d8548c', '#ff8fbb', '#ffd5e4')),
 'ranger':   dict(w='bow', cream=R('#2d5a3c', '#458251', '#6fae62', '#a9d383'), skirt=R('#4a3327', '#6d4c36', '#8f6a48'), shirt=R('#c9b28c', '#f3e6c6'), hem=rgb('#c87b4d'), hat=R('#2a5439', '#41794c', '#66a45d', '#9cca7b')),
 'rogue':    dict(w='dagger', cream=R('#2a2440', '#443a63', '#64578a', '#8f80b5'), skirt=R('#1f1d2e', '#302e46', '#47456a'), shirt=R('#5b2f47', '#8a4a66'), hem=rgb('#8a4a66'), hat=R('#251f3a', '#3d3459', '#5a4e7e', '#8273a9')),
 'acolyte':  dict(w='mace', cream=R('#a79bb0', '#d2c9d6', '#f2ecee', '#ffffff'), skirt=R('#8d8aa8', '#c4c1d8', '#ebe8f4'), shirt=R('#b8894a', '#e8c06a'), hem=GOLD[1], hat=R('#aea3b8', '#dad2de', '#f7f2f3', '#ffffff')),
 'summoner': dict(w='staff', cream=R('#4a3288', '#7150bd', '#9d7be4', '#cdb4fa'), skirt=R('#33265c', '#4d3b85', '#6c57ab'), shirt=R('#2f8f8a', '#63cdb9'), hem=rgb('#63cdb9'), hat=R('#412c7a', '#6546ab', '#8c69d6', '#bb9ff4'), orb=R('#2b8f93', '#5fd8c4', '#d2fff0')),
}
HAIRS = ['bob', 'long', 'twin', 'short']
H = [rgb(c) for c in hero.PAL['hair']]; S = [rgb(c) for c in hero.PAL['scarf']]

def lock(pts, rs, seed=0):
    """A strand of hair: thick line through pts with radius rs[i], lit from the upper left."""
    px = {}
    for y in range(64):
        for x in range(64):
            for (ax, ay), (bx, by), r0, r1 in zip(pts, pts[1:], rs, rs[1:]):
                vx, vy = bx - ax, by - ay; L = vx * vx + vy * vy or 1
                k = max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / L)); r = r0 + (r1 - r0) * k
                dx, dy = x - ax - k * vx, y - ay - k * vy
                if math.hypot(dx, dy) <= r:
                    v = (dx * .8 + dy * .3) / max(r, .1)
                    px[x, y] = H[2 if v < -.35 else 1 if v < .35 else 0]
    return px

class Kit:
    def __init__(s, job, hair='bob', shorts=False):
        s.k = KIT[job]; s.job = job; s.style = hair; s.shorts = shorts; s.weapon = s.k['w']
        s.map = {}
        for m in ('cream', 'skirt', 'shirt'):
            for a, b in zip(hero.PAL[m], s.k.get(m, [])): s.map[rgb(a)] = b
    def tint(s, im):
        a = np.array(im); src = a[..., :3].copy()
        for c, n in s.map.items(): a[(src == c).all(-1) & (a[..., 3] > 0), :3] = n
        return Image.fromarray(a)

    # ---- weapon in the hand / on the back
    def hold(s, hand, deg, up=15):
        w = s.weapon
        if w == 'sword': return lambda p: p.sword(hand, deg)
        if w == 'dagger': return lambda p: p.sword(hand, deg, 11)
        if w == 'mace': return lambda p: p.mace(hand, deg)
        if w == 'staff': return lambda p: p.staff(hand, deg, up, 13, s.k['orb'])
    def stow(s, p, d):
        w = s.weapon
        if w == 'sword': p.sword(*(((21, 20), 52, 24) if not d else ((41, 20), 118, 22)))
        elif w == 'mace': p.mace(*(((36, 42), -128, 27) if not d else ((28, 40), -60, 23)))
        elif w == 'staff': p.staff(*(((28, 34), -122, 19, 14) if not d else ((35, 31), -68, 14, 14)), s.k['orb'])
        elif w == 'bow': p.bow(*(((22, 27), 200) if not d else ((37, 28), 25)), None, 14)
        elif w == 'dagger': p.sword(*(((24, 34), 125, 11) if not d else ((36, 34), 25, 11)))
    def shoulder(s, p, at):
        if s.job != 'swordman': return
        x0, y0 = at; px = {}
        for y in range(-3, 3):
            for x in range(-3, 4):
                if (x / 3.4) ** 2 + (y / 2.9) ** 2 <= 1: px[x0 + x, y0 + y] = STEEL[3 if x + y < -3 else 2 if x + y < 1 else 1] if y < 2 else GOLD[1]
        p.part(px)

    # ---- hair that hangs behind the body
    def hair_behind(s, p, f, d, dx=0, dy=0):
        t = top(f) + dy; X = lambda x: (x if not d else 64 - x) + dx
        if s.style == 'long' and not d:
            p.part(lock([(X(28), t + 8), (X(25), t + 16), (X(25), t + 26)], [4, 4.2, 1.2])); p.part(lock([(X(38), t + 9), (X(39.5), t + 17), (X(39), t + 22)], [2, 1.8, .6]))
        if s.style == 'twin' and not d: s.tails(p, t, dx, d)
    def tails(s, p, t, dx, d):
        a, b = ((24, 41) if not d else (23, 40))
        for x, k in ((a, -1), (b, 1)):
            r = 1 if (k < 0) != bool(d) else .82
            p.part(lock([(x + dx, t + 6), (x + k * 4 + dx, t + 11), (x + k * 4 + dx, t + 17), (x + k * 2 + dx, t + 23)], [1.8, 3 * r, 2.7 * r, .5]))
            p.part({(x + a_ + dx, t + 5 + b_): S[2 if b_ < 1 else 1] for a_ in (-1, 0, 1) for b_ in (0, 1)})

    # ---- body picture with clothes, hair and hat
    def dress(s, f, d):
        f = f.copy(); t = top(f); m = mat(f)
        for y in range(t + 24, t + 26):                                              # coloured hem on the jacket
            for x in range(64):
                if m[y, x] == 'cream' and y == t + 24 and s.k.get('hem'): f[y, x] = -9
        if s.shorts:                                                                 # shorts: cover the leg down to the knee
            for y in range(t + 30, t + 35):
                for x in range(64):
                    if m[y, x] in ('skin', 'sock') and 25 < x < 39: f[y, x] = ID['skirt', 1 if m[y, x - 1] != 'line' else 2] if y < t + 34 else ID['skirt', 0]
        if s.style == 'short':                                                       # cropped sides
            for y in range(t + 9, t + 13):
                xs = np.nonzero(f[y] >= 0)[0] if y < t + 12 else []
                if len(xs):
                    for x in ((xs[0], xs[0] + 1) if not d else (xs[0], xs[0] + 1, xs[-1] - 1, xs[-1])):
                        if mat(f)[y, x] in ('hair', 'line'): f[y, x] = -1
                    e = np.nonzero(f[y] >= 0)[0]
                    f[y, e[0]] = ID['line', 0]
                    if d: f[y, e[-1]] = ID['line', 0]
        hem = f == -9; f[hem] = ID['cream', 0]; p = Pic(); p.body(np.array(hero.image(f)))
        if hem.any(): p.a[hem] = (*s.k['hem'], 255)
        if s.job == 'swordman': s.shoulder(p, (27, t + 18) if not d else (37, t + 18))
        if s.style == 'short' and s.job in ('novice', 'rogue', 'acolyte'):
            sg = 1 if not d else -1
            for x, y, r in ((28, 2, 2.4), (32, 0, 2.8), (36, 2, 2.2)): p.part(lock([(32 + (x - 32) * sg, t + y + 2), (32 + (x - 34) * sg, t + y - 2)], [r, .4]), None if y else rgb(hero.PAL['line'][0]))
        if d and s.style == 'long':
            p.part(lock([(32, t + 8), (32, t + 17), (31, t + 27)], [6.4, 6.2, 2]))
            for x in (28, 31, 35):
                for y in range(t + 10, t + 24):
                    if p.a[y, x, 3]: p.a[y, x] = (*H[0 if x != 28 else 3], 255)
        if d and s.style == 'twin': s.tails(p, t, 0, d)
        getattr(s, 'hat_' + s.job)(p, t, d); return p.a

    # ---- hats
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
    def hat_novice(s, p, t, d): pass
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
        a = p.a; r = s.k['hat']; px = {}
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
