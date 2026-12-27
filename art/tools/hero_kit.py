"""What the hero wears: 7 outfits (novice + 6 first classes) and 10 hair styles. One sheet per outfit and hair style.
Sheets keep the base palette (hero.PAL): the game puts on the colours of the class, hair, skin, eyes, legs and dyes by exact colour.
Class colours are written to game/js/kit.js by build.py. Hats and other extras are in hero_acc.py."""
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
HAIRS = ['bob', 'long', 'twin', 'short', 'pony', 'bun', 'braid', 'wavy', 'spiky', 'side']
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

def wave(pts, r):
    """Curly strand: a chain of soft balls along pts."""
    px = {}; n = 9
    for i in range(n + 1):
        u = i / n * (len(pts) - 1); j = min(int(u), len(pts) - 2); k = u - j; (ax, ay), (bx, by) = pts[j], pts[j + 1]
        x, y = ax + (bx - ax) * k + (1.1 if i % 2 else -1.1), ay + (by - ay) * k; px.update(ball(x, y, r * (1 - .45 * (i / n) ** 3) - .5 * (i % 2)))
    return px
def ball(cx, cy, r):
    return {(x, y): H[3 if (x - cx) + (y - cy) < -r * .9 else 2 if (x - cx) + (y - cy) * .8 < 0 else 1 if (x - cx) + (y - cy) < r * .8 else 0]
            for y in range(64) for x in range(64) if math.hypot(x - cx, y - cy) <= r}

class Kit:
    pic = Pic
    def __init__(s, job, hair='bob'): s.k = KIT[job]; s.job = job; s.style = hair; s.weapon = s.k['w']
    def tint(s, im): return im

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
        if s.style == 'wavy' and not d:
            for a, k in ((26, -1), (38, 1)): p.part(wave([(X(a), t + 8), (X(a + k * 2.5), t + 16), (X(a + k * 2), t + 26)], 4.4 if k < 0 else 2.6))
        if s.style == 'pony' and not d: p.part(lock([(X(26), t + 3), (X(20.5), t + 5), (X(18.5), t + 13), (X(21), t + 21)], [1.8, 3.2, 3, .5])); s.tie(p, X(24), t + 3)
        if s.style == 'side' and not d: p.part(lock([(X(40), t + 8), (X(44), t + 13), (X(43.5), t + 19), (X(41.5), t + 25)], [1.6, 2.9, 2.7, .5]))
        if s.style == 'bun':
            for a in (25.5, 38.5): p.part(ball(X(a), t + .5, 3.5))
    def tie(s, p, x, y): p.part({(round(x) + a, y + b): S[2 if b < 1 else 1] for a in (0, 1) for b in (-1, 0, 1)})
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
                if m[y, x] == 'cream' and y == t + 24: f[y, x] = -9
        leg = np.arange(64)[:, None] >= t + 31                                       # bare legs get their own colours: stockings, shorts, trousers
        for i in range(3):
            f[(f == ID['skin', i]) & leg] = ID['thigh', i]
            f[(f == ID['thigh', i]) & (np.arange(64)[:, None] >= t + 35)] = ID['calf', i]
        if s.style in ('short', 'spiky'):                                                       # cropped sides
            for y in range(t + 9, t + 13):
                xs = np.nonzero(f[y] >= 0)[0] if y < t + 12 else []
                if len(xs):
                    for x in ((xs[0], xs[0] + 1) if not d else (xs[0], xs[0] + 1, xs[-1] - 1, xs[-1])):
                        if mat(f)[y, x] in ('hair', 'line'): f[y, x] = -1
                    e = np.nonzero(f[y] >= 0)[0]
                    f[y, e[0]] = ID['line', 0]
                    if d: f[y, e[-1]] = ID['line', 0]
        hem = f == -9; f[hem] = ID['hem', 0]; p = Pic(); p.body(np.array(hero.image(f)))
        if s.job == 'swordman': s.shoulder(p, (27, t + 18) if not d else (37, t + 18))
        if s.style == 'spiky':
            sg = 1 if not d else -1; Y = lambda x: 32 + (x - 32) * sg
            for ax, ay, bx, by, r in ((26, 6, 20, 3, 2.6), (25, 9, 20, 10, 2), (27, 3, 23, -3, 2.8), (31, 2, 30, -5, 3), (35, 2, 37, -5, 2.8), (38, 4, 43, 0, 2.2)): p.part(lock([(Y(ax), t + ay), (Y(bx), t + by)], [r, .4]))
            p.part({(x, y): H[2 if x < 34 else 1] for x in range(26, 38) for y in range(t + 2, t + 5) if abs(x - 31.5) < 3 + y - t}, None)
        if s.style == 'short':
            sg = 1 if not d else -1
            for x, y, r in ((28, 2, 2.4), (32, 0, 2.8), (36, 2, 2.2)): p.part(lock([(32 + (x - 32) * sg, t + y + 2), (32 + (x - 34) * sg, t + y - 2)], [r, .4]), None if y else rgb(hero.PAL['line'][0]))
        if d and s.style == 'long':
            p.part(lock([(32, t + 8), (32, t + 17), (31, t + 27)], [6.4, 6.2, 2]))
            for x in (28, 31, 35):
                for y in range(t + 10, t + 24):
                    if p.a[y, x, 3]: p.a[y, x] = (*H[0 if x != 28 else 3], 255)
        if d and s.style == 'twin': s.tails(p, t, 0, d)
        if d and s.style == 'wavy':
            p.part(wave([(28, t + 9), (26.5, t + 17), (28, t + 26)], 4)); p.part(wave([(36, t + 9), (37.5, t + 17), (36, t + 26)], 4)); p.part(wave([(32, t + 8), (32, t + 18), (32, t + 27)], 4.4), None)
        if d and s.style == 'pony': p.part(lock([(32, t + 3), (32, t + 9), (31, t + 17), (30, t + 24)], [2.4, 3.6, 3, .5])); s.tie(p, 31, t + 3)
        if d and s.style == 'side': p.part(lock([(24, t + 8), (20, t + 13), (20.5, t + 19), (22.5, t + 25)], [1.6, 2.9, 2.7, .5])); s.tie(p, 22, t + 9)
        if not d and s.style == 'side': s.tie(p, 40, t + 8)
        if s.style == 'braid':
            x0, x1, n = (27, 26, 5) if not d else (32, 31, 6)
            for i in range(n): p.part(ball(x0 + (x1 - x0) * i / n + (.6 if i % 2 else -.6), t + (12.5 if not d else 11) + i * 2.9, 2.5 - i * .12))
            y = t + (13 if not d else 11) + n * 3; s.tie(p, x1, y); p.part(lock([(x1 + .5, y + 2), (x1 + .5, y + 5)], [1.5, .6]))
        return p.a
