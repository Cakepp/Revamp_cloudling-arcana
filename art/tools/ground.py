"""First map: cotton meadow (left) fading into the balloon-mushroom forest (right), a cobbled village square and dirt paths.
World size and path shape are repeated in game/js/map.js: change both together."""
import math, random
import numpy as np
from PIL import Image
W, H = 1792, 1088
VX, VY, VR = 262, 560, 178                      # village square: centre and half width (half height = half of that)
FOREST = 1040                                  # x where the forest begins
G = ['#6d9e4c', '#7dab54', '#92bb5b']            # shade, base, sun
F = ['#3c7358', '#478563', '#58986c']            # forest floor
FB = ['#326350', '#64a677', '#86bf85']
STONE = ['#8f7f78', '#b8a794', '#d3c4aa', '#e6dbc2']
BL = ['#5b8a45', '#94bd5e', '#b2d272']
D = ['#a97f55', '#c39a68', '#d6b27e', '#8b6546']  # path
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def noise(rng, cx, cy):
    """Smooth value noise, cells cx by cy pixels."""
    gw, gh = W // cx + 3, H // cy + 3; g = rng.random((gh, gw))
    x, y = np.arange(W) / cx, np.arange(H) / cy
    xi, yi = x.astype(int), y.astype(int); s = lambda t: t * t * (3 - 2 * t)
    fx, fy = s(x - xi)[None], s(y - yi)[:, None]
    return (g[yi][:, xi] * (1 - fx) + g[yi][:, xi + 1] * fx) * (1 - fy) + (g[yi + 1][:, xi] * (1 - fx) + g[yi + 1][:, xi + 1] * fx) * fy
def path_y(x): return 560 + 74 * math.sin((x - 262) / 190)
def path_x(y): return 700 + 60 * math.sin(y / 120)          # side path, up and down from the main one
def build():
    rng = np.random.default_rng(11); r = random.Random(5)
    n = noise(rng, 96, 44) * .72 + noise(rng, 30, 15) * .28
    z = np.where(n < .42, 0, np.where(n > .62, 2, 1))
    wob = noise(rng, 26, 14)
    dirt = np.zeros((H, W), bool)
    for x in range(200, W - 60):
        c = path_y(x); g = 1 if x < W - 160 else (W - 60 - x) / 100
        a, b = int(c - (13 + 9 * wob[int(c) - 15, x]) * g), int(c + (13 + 9 * wob[min(H - 1, int(c) + 15), x]) * g); dirt[a:b, x] = True
    for y in range(150, H - 130):
        c = path_x(y); g = min(1, (y - 150) / 90, (H - 130 - y) / 90) ** .5; dirt[y, int(c - (18 + 14 * wob[y, int(c) - 20]) * g):int(c + (18 + 14 * wob[y, int(c) + 20]) * g)] = True
    yy, xx = np.mgrid[0:H, 0:W]
    town = np.hypot((xx - VX) / VR, (yy - VY) / (VR / 2)) + (wob - .5) * .1 < 1
    dirt |= np.hypot((xx - VX) / (VR + 16), (yy - VY) / (VR / 2 + 9)) + (wob - .5) * .1 < 1
    wood = xx + (noise(rng, 70, 34) - .5) * 240 > FOREST
    # blades: the lighter/greener area grows 1-3px up over whatever is behind it
    lay = np.where(dirt, -1, z)
    out = lay.copy()
    for x in range(W):
        k = r.choice((0, 0, 1, 2, 3))
        for y in range(1, H):
            if lay[y, x] != lay[y - 1, x] and lay[y, x] >= 0: out[max(0, y - k):y, x] = lay[y, x]
    im = np.zeros((H, W, 3), np.uint8)
    for i, c in enumerate(G): im[out == i] = rgb(c)
    for i, c in enumerate(F): im[(out == i) & wood] = rgb(c)
    dd = out == -1; im[dd] = rgb(D[1])
    m = noise(rng, 22, 8); im[dd & (m > .66)] = rgb(D[2]); im[dd & (m < .27)] = rgb(D[0])
    for x in range(W):                               # shaded lip where grass meets dirt
        for y in range(1, H - 1):
            if dd[y, x] and not dd[y - 1, x]: im[y, x] = rgb(D[3])
    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H: im[y, x] = rgb(c)
    # cobbles: rounded stones laid in staggered rows, lit from the top left
    im[town] = rgb(STONE[0])
    for j in range(-1, H // 8 + 1):
        for i in range(-1, W // 15 + 1):
            cx, cy = i * 15 + (j % 2) * 7 + r.randint(-1, 1), j * 8 + 4
            if abs(cx - VX) > VR + 20 or abs(cy - VY) > VR / 2 + 12: continue
            w, base = 6.6 + r.random(), 2 if r.random() < .75 else 1
            for y in range(cy - 4, cy + 4):
                for x in range(cx - 8, cx + 9):
                    d = (abs(x - cx) / w) ** 2.6 + (abs(y - cy + .5) / 3.6) ** 2.6
                    if d <= 1 and town[y, x]: im[y, x] = rgb(STONE[min(3, base + 1) if (x - cx) * .4 + (y - cy) < -2.6 else base - 1 if y - cy > 1 and x > cx else base])
    for x in range(W):
        for y in np.nonzero(town[1:, x] & ~town[:-1, x])[0]: im[y + 1, x] = rgb(D[3])
    dd = dd | town
    for _ in range(W * H // 330):                    # loose blades
        x, y = r.randrange(W), r.randrange(4, H)
        if town[y, x]: continue
        if out[y, x] < 0:
            if r.random() < .25: put(x, y, D[2]); put(x + 1, y, D[2]); put(x, y + 1, D[3]); put(x + 1, y + 1, D[3])
            continue
        c = r.choice((FB if wood[y, x] else BL)[:2]); h = r.choice((2, 2, 3))
        for a in range(h): put(x + (a == h - 1 and r.random() < .5), y - a, c)
    for _ in range(W * H // 3600):                   # tufts and tiny flowers
        x, y = r.randrange(6, W - 6), r.randrange(6, H - 6)
        if (out[y - 4:y + 3, x - 4:x + 6] < 0).any() or town[y, x]: continue
        BL_ = FB if wood[y, x] else BL
        if r.random() < .55:
            for a, b in ((0, 0), (1, -1), (1, -2), (2, 0), (3, -1), (3, -2), (3, -3), (4, 0), (5, -1), (6, -2)): put(x + a, y + b, BL_[2] if b < -1 else BL_[1])
            for a in range(1, 5): put(x + a, y + 1, BL_[0])
        else:
            pc = r.choice(('#e7dcff', '#bfe8ff', '#ffd2dc') if wood[y, x] else ('#fff6e6', '#ffd2dc', '#ffe07a')); 
            for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1)): put(x + a, y + b, pc)
            put(x, y, '#f0a63c' if pc != '#ffe07a' else '#d9762e'); put(x, y + 2, BL_[0]); put(x + 1, y + 3, BL_[0])
    return Image.fromarray(im)
