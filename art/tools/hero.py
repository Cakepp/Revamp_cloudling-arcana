"""The hero (red-scarf girl): walk frames, back view and its legs. hero_act.py builds the sheets from these.
In : art/ref/jp_urban_studio_64_walk_SE_8f.png  (nb3-pixel-craft, CC0) - 8 walk frames facing down-right
Left-facing directions are mirrored by the game. Foot anchor is (FX, FY)."""
import math, os
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__))
FX, FY, N = 32, 55, 8
PAL = {  # material ramps, dark -> light
 'line': ['#241927'],
 'hair': ['#33222f', '#443043', '#56404d', '#6a4d5c'],
 'skin': ['#cf7f6c', '#eda98f', '#fbd6b4'],
 'scarf': ['#5e2230', '#86263c', '#a93649', '#c9525c'],
 'cream': ['#a98270', '#d7b396', '#f1ddc2', '#fbf0dc'],
 'shirt': ['#5c7063', '#7d937d'],
 'bag': ['#6b3b2c', '#96543a', '#c87b4d'],
 'skirt': ['#262532', '#3a4157', '#4c5672'],
 'sock': ['#a8a09b', '#c9c0c8', '#f4efe6'],
 'shoe': ['#47272c', '#6c423b'],
}
BASE = sum(len(v) for v in PAL.values())     # colours the source picture is matched to
# Same looks, but one step apart in RGB, so the game can recolour these parts on their own (exact colour match in game/js/art.js).
PAL.update(eye=['#3a2233'], thigh=['#cf7f6d', '#eda990', '#fbd6b5'], calf=['#cf7f6e', '#eda991', '#fbd6b6'], hem=['#a98271'])
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
NAMES = [(m, i) for m in PAL for i in range(len(PAL[m]))]
COLS = np.array([rgb(PAL[m][i]) for m, i in NAMES], float)
def lab(c):
    c = np.asarray(c, float) / 255
    c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    x = c @ np.array([[.4124, .3576, .1805], [.2126, .7152, .0722], [.0193, .1192, .9505]]).T / [.9505, 1, 1.089]
    f = np.where(x > .008856, np.cbrt(x), 7.787 * x + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)
CLAB = lab(COLS)
ID = {n: k for k, n in enumerate(NAMES)}
def mat(ix): return np.array([NAMES[i][0] if i >= 0 else '' for i in ix.ravel()]).reshape(ix.shape)

def load():
    """-> 8 index images (64x64, -1 = clear) on the fixed palette."""
    a = np.array(Image.open(os.path.join(HERE, '../ref/jp_urban_studio_64_walk_SE_8f.png')).convert('RGBA'))
    d = ((lab(a[..., :3])[:, :, None] - CLAB[:BASE]) ** 2).sum(-1)
    ix = d.argmin(-1); ix[a[..., 3] == 0] = -1
    return [ix[:, i * 64:i * 64 + 64].copy() for i in range(N)]

HEAD_H = 13                      # rows from the top outline down to the chin
def top(f): return int(np.where((f >= 0).any(1))[0][0])
def head_box(f):
    t = top(f); xs = np.where((f[t:t + HEAD_H] >= 0).any(0))[0]
    return t, int(xs[0]), int(xs[-1]) + 1


# Back of the head (facing up-right), hand drawn on the mirrored head silhouette.
# 0-3 = hair ramp dark -> light, one row per head row from row 1; col 0 = left edge of the head box.
BACK = """
.......2222......
.....22333222....
....2333333222...
...233332333222..
...233322332221..
..22333212322211.
..22232212221211.
..12221211221211.
.1122121112112111
.1112111011111011
.0111011011011010
..01100100100100.
""".split()

def fix_heads(fr):
    """One head for every frame (moved with the walk bob), so hair and eyes never flicker."""
    t0, x0, x1 = head_box(fr[0]); h = fr[0][t0:t0 + HEAD_H - 1, x0:x1].copy()
    for f in fr:
        t = top(f); f[t:t + HEAD_H - 1, x0:x1] = h
        for x, y in ((33, 9), (36, 8)): f[t + y, x] = ID['eye', 0]
    return fr

def blink(f):
    f = f.copy(); t = top(f); m = mat(f)
    for y in range(t + 7, t + 11):
        for x in range(33, 38):
            if m[y, x] in ('line', 'shoe', 'eye') and x < 37: f[y, x] = ID['skin', 2]
    for x in (33, 36): f[t + 9, x] = ID['shoe', 0]
    return f

def idle(f):
    """Breathing pose: everything above the skirt sinks 1px."""
    g = f.copy(); t = top(f); cut = t + 25
    g[t + 1:cut + 1] = f[t:cut]; g[t] = -1
    return g

def back(f):
    """Down-right frame -> up-right frame. Mirrored, then the front of the body is repainted as the back.
    Only good for the head and torso: mirrored legs step the wrong way, so rear() gives it new ones."""
    g = f[:, ::-1].copy(); m = mat(g); t = top(g)
    xs = np.where((g[t:t + HEAD_H] >= 0).any(0))[0]; x0 = int(xs[0])
    solid = g >= 0
    for r, row in enumerate(BACK, 1):
        for c, ch in enumerate(row):
            y, x = t + r, x0 + c
            if not solid[y, x]: continue
            edge = not (solid[y, x - 1] and solid[y, x + 1] and solid[y - 1, x])
            if ch != '.' and not (edge and m[y, x] == 'line'): g[y, x] = ID['hair', int(ch)]
    y = t + 12                                   # hair tips over the scarf
    for x in range(x0 + 3, x0 + 15):
        if m[y, x] != 'line': g[y, x] = ID['hair', 0] if (x - x0) % 3 else ID['scarf', 0]
    m = mat(g)
    for y in range(t + 13, t + 27):              # shirt and jacket opening -> jacket back
        for x in range(64):
            if m[y, x] == 'shirt': g[y, x] = ID['cream', 2]
            elif m[y, x] == 'shoe' and solid[y, x - 1] and solid[y, x + 1]: g[y, x] = ID['cream', 1]
            elif m[y, x] in ('line', 'skirt') and y < t + 25 and solid[y - 1:y + 2, x - 1:x + 2].all(): g[y, x] = ID['cream', 0]
    return g

def nubs(px):
    """Drop single pixels that stick out of a shape."""
    for q in [q for q in px if sum((q[0] + a, q[1] + b) in px for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))) < 2]: del px[q]

def limb(put, a, b, r0, r1, m, dark):
    """Tapered limb on the index picture, lit from the left."""
    (ax, ay), (bx, by) = a, b; vx, vy = bx - ax, by - ay; L = vx * vx + vy * vy or 1; n = len(PAL[m]) - 1
    for y in range(64):
        for x in range(64):
            k = max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / L)); dx, dy = x - ax - k * vx, y - ay - k * vy
            if math.hypot(dx, dy) <= r0 + (r1 - r0) * k: put[x, y] = ID[m, max(0, n - dark - (dx > .6))]

def leg(g, hip, foot, lift, pitch, dark):
    """One leg seen from behind while walking up-right: thigh, knee bending forward (right), sock, shoe with the toe to the right."""
    hx, hy = hip; ax, ay = foot[0], foot[1] - lift - 3 - (pitch > .3)
    A, B = 5.8, 6.1; D = min(math.hypot(ax - hx, ay - hy), A + B - .05); u = math.atan2(ay - hy, ax - hx)
    q = math.acos(max(-1, min(1, (A * A + D * D - B * B) / (2 * A * D)))); knee = (hx + A * math.cos(u - q), hy + A * math.sin(u - q))
    px = {}; limb(px, hip, knee, 2.2, 2.0, 'skin', dark); limb(px, knee, (ax, ay), 2.0, 1.6, 'skin', dark)
    mid = (knee[0] + (ax - knee[0]) * .5, knee[1] + (ay - knee[1]) * .5); limb(px, mid, (ax, ay), 1.9, 1.6, 'sock', dark)
    c, n = math.cos(pitch), math.sin(pitch)
    for y in range(64):                                                          # shoe: round heel, sole darker
        for x in range(64):
            X, Y = x - ax, y - ay - 1.6; a, b = X * c + Y * n, -X * n + Y * c
            if -2.2 <= a <= 3.6 and -1.2 + max(0, a - 1.5) * .45 <= b <= 1.35: px[x, y] = ID['shoe', 0 if b > .5 or dark else 1]
    nubs(px)
    for (x, y) in px:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in px: g[y + b, x + a] = ID['line', 0]
    for (x, y), v in px.items(): g[y, x] = v

def rear(torso, right, left, bob=0):
    """Back view = torso (already seen from behind) on new legs. right / left = (forward, lift, pitch) of each foot;
    forward > 0 is up-right, the way the hero goes. The left leg is the far one."""
    t = top(torso); up = torso.copy(); up[t + 31:] = -1
    if bob: up = np.roll(up, bob, 0)
    g = np.full_like(torso, -1); hy = t + bob + 28.5
    for (f, lift, pitch), x, y, dark in ((left, 29.6, 53, 1), (right, 34.2, 54, 0)):
        leg(g, (x, hy), (x - .6 + f, y - f * .3), lift, pitch, dark)
    k = up >= 0; g[k] = up[k]; return g

def stride(k):
    """Foot of a leg at walk step k (0-8): 0 lands in front, 0-4 on the ground sliding back, 4-8 swings forward."""
    k %= 8
    if k <= 4: return 5.4 - 2.7 * k, 0, (-.25, 0, 0, .1, .55)[int(k)]
    u = (k - 4) / 4; return -5.4 * math.cos(u * math.pi), (0, 3.4, 3.0, 1.4)[int(k) - 4], (0, .75, .3, -.1)[int(k) - 4]

BOB = [0, 1, 0, -1, 0, 1, 0, -1]
def rear_walk(torso): return [rear(torso, stride(k), stride(k + 4), BOB[k]) for k in range(8)]

def image(f):
    o = np.zeros((64, 64, 4), np.uint8); k = f >= 0
    o[k] = np.c_[COLS[f[k]], np.full(k.sum(), 255)]
    return Image.fromarray(o)
