"""First map: cotton meadow (left) fading into the balloon-mushroom forest (right), a cobbled village square and dirt paths.
World size and path shape are repeated in game/js/map.js: change both together."""
import math, random
import numpy as np
import town as kit
from PIL import Image
W, H = 1792, 1088
VH = H + 130                                   # picture height: the island ends in a cliff, sky shows below (clear pixels)
NORTH, SOUTH = 92, H - 30                      # foot of the back cliff, edge of the front cliff
PONDS = [(330, 250, 74), (1350, 905, 66)]  # x, y, half width (half height = half of that)
WATER = ['#2f6f9e', '#3f8fc0', '#5fb4dc', '#93d6ee', '#d6f4fb']
BANK = ['#6e4d38', '#8b6546', '#a97f55']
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
def stone(x, y, sw=17, sh=11): return kit.stones(x, y, sw, sh, 5)
def wall(im, x, y0, y1, lip, pal, fade=0):
    """One column of cliff face from y0 to y1, stones getting darker downwards, grass hanging over the top by lip pixels."""
    for y in range(max(0, y0), y1):
        t = stone(x, y); k = (y - y0) / max(1, y1 - y0)
        if t and k > .62: t -= 1
        if t > 1 and k > .85: t -= 1
        c = kit.ROCK[t] if y > y0 + lip + 3 else kit.ROCK[max(0, t - 2)]
        if fade: c = tuple(round(v + (w - v) * k * fade) for v, w in zip(c, (92, 104, 150)))
        im[y, x] = c
    for y in range(max(0, y0), min(y1, y0 + lip)): im[y, x] = rgb(pal[0] if y > y0 + lip - 2 else pal[1])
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
    # plaza stands a step above the grass: a curb along its front edge
    for x in range(VX - VR - 14, VX + VR + 14):
        col = np.nonzero(town[:, x])[0]
        if len(col):
            y = col.max()
            for k in range(5): im[y + 1 + k, x] = kit.ROCK[0 if k == 4 or (x + k // 3 * 6) % 13 == 0 else 3 if k == 0 else 2 if k < 3 else 1]
            im[y, x] = rgb(STONE[3])
    # ponds: inner bank, deep and shallow water, lily pads, stones on the rim
    for px, py, R in PONDS:
        edge = lambda x, y: math.hypot((x - px) / R, (y - py) / (R / 2)) + (wob[y, x] - .5) * .16
        for y in range(py - R // 2 - 14, py + R // 2 + 16):
            for x in range(px - R - 14, px + R + 14):
                d = edge(x, y)
                if d < 1: up = edge(x, y - 5) >= 1; up2 = edge(x, y - 9) >= 1; im[y, x] = rgb(BANK[0] if edge(x, y - 2) >= 1 else BANK[1] if up else WATER[0] if up2 else WATER[1] if d < .62 else WATER[2] if d < .93 or y < py else WATER[3])
                elif d < 1.07: im[y, x] = rgb((FB if wood[y, x] else BL)[2 if y < py else 0])
        for i in range(9):
            a = r.random() * 6.283; q = .3 + r.random() * .4; x0, y0 = round(px + math.cos(a) * R * q), round(py + 4 + math.sin(a) * R / 2 * q); w = r.choice((5, 6, 7))
            for y in range(-w // 2, w // 2 + 1):
                for x in range(-w, w + 1):
                    v = (x / w) ** 2 + (y / (w / 2)) ** 2
                    if v <= 1 and not (x > 0 and abs(y) < x * .3): im[y0 + y, x0 + x] = rgb('#58a860' if (x + y * 2) > 0 else '#7fcf74'); im[y0 + y + 1, x0 + x] = im[y0 + y + 1, x0 + x] if v < .6 else rgb(WATER[0])
            if i % 3 == 0:
                for a, b, c in ((0, -1, '#ffffff'), (-1, 0, '#ffd2dc'), (1, 0, '#ffb8ca'), (0, 0, '#ffe07a'), (0, 1, '#ff9cb5'), (-1, -1, '#ffffff'), (1, -1, '#ffd2dc')): put(x0 + a, y0 - 1 + b, c)
        for i in range(26):
            a = i / 26 * 6.283 + r.random() * .2; x0, y0 = round(px + math.cos(a) * R * 1.03), round(py + 1 + math.sin(a) * R * .515); w = r.choice((3, 4, 5, 6))
            if r.random() < .3: continue
            for y in range(-w // 2 - 1, w // 2 + 2):
                for x in range(-w - 1, w + 2):
                    v = math.hypot(x / w, y / (w * .62))
                    if v <= 1.25: im[y0 + y, x0 + x] = kit.ROCK[0] if v > 1 else kit.ROCK[4 if x + y * 2 < -w * .7 else 3 if x + y * 2 < w * .5 else 2]
    # back cliff and front cliff
    out_ = np.zeros((VH, W, 4), np.uint8); out_[:H, :, :3] = im; out_[:H, :, 3] = 255; im = out_[..., :3].copy(); al = np.zeros((VH, W), np.uint8); al[:H] = 255
    up = noise(rng, 88, 40)[10]; dn = noise(rng, 70, 40)[10]; sm = noise(rng, 34, 40)[10]; tip = noise(rng, 46, 40)[10]
    for x in range(W):
        pal = (FB[0], F[0], F[1], F[2]) if wood[60, x] else (BL[0], G[0], G[1], G[2]); lip = r.choice((2, 3, 3, 4, 5, 7))
        y1 = round(NORTH - 8 + 12 * sm[x]); y0 = round(20 + 26 * up[x]); wall(im, x, y0, y1, lip, pal)
        for k in range(3): im[y1 + k, x] = im[y1 + k, x] * .72 if k < 2 else im[y1 + k, x] * .86                       # contact shade at the foot
        if y0 > 1: im[y0 - 1, x] = rgb(pal[3])
        ye = round(SOUTH - 6 + 14 * dn[x]); yb = round(ye + 38 + 50 * tip[x] * (.5 + .5 * sm[x])); im[ye:, x] = 0; al[ye:, x] = 0; wall(im, x, ye, min(VH, yb), lip, (BL[0], G[0]) if not wood[H - 40, x] else (FB[0], F[0]), .55); al[ye:min(VH, yb), x] = 255
        im[ye - 1, x] = rgb(pal[3]); im[ye - 2, x] = rgb((FB if wood[H - 40, x] else BL)[2])
    return Image.fromarray(np.dstack([im, al]))

def arena():
    """Boss clearing behind the purple gate, 800x600: ring of light earth 300 wide on each side of (400, 320), dark forest around."""
    global W, H
    keep = W, H; W, H = 800, 600; rng = np.random.default_rng(21); r = random.Random(8)
    n = noise(rng, 90, 42) * .7 + noise(rng, 28, 14) * .3; wob = noise(rng, 30, 15); m = noise(rng, 64, 30) * .7 + noise(rng, 20, 9) * .3; yy, xx = np.mgrid[0:H, 0:W]
    pal = R('#2c5a4a', '#347060', '#40826c', '#58986c'); E = R('#5e4a5a', '#7c6470', '#9a8088', '#b89c9c'); im = np.zeros((H, W, 3), np.uint8)
    im[:] = pal[1]; im[n < .42] = pal[0]; im[n > .62] = pal[2]
    d = np.hypot((xx - 400) / 312, (yy - 320) / 156) + (wob - .5) * .07; ring = d < 1
    im[ring] = E[2]; im[ring & (m > .64)] = E[3]; im[ring & (m < .3)] = E[1]
    for q in (.5, .86):                                                     # rune circle of set stones
        k = int(200 * q)
        for i in range(k):
            a = i / k * 6.283; x0, y0 = round(400 + math.cos(a) * 312 * q), round(320 + math.sin(a) * 156 * q)
            if i % 6 == 5: continue
            for y in range(-2, 3):
                for x in range(-5, 6):
                    if abs(x / 5.2) ** 2.4 + abs(y / 2.6) ** 2.4 <= 1: im[y0 + y, x0 + x] = STONE_[3 if x + 2 * y < -4 else 2 if x + 2 * y < 3 else 1]
                    elif abs(x / 6) ** 2.4 + abs(y / 3.3) ** 2.4 <= 1: im[y0 + y, x0 + x] = E[0]
    for i in range(6):                                                      # glowing mushroom runes
        a = i / 6 * 6.283 + .5; x0, y0 = round(400 + math.cos(a) * 212), round(320 + math.sin(a) * 106)
        for x, y in [(x, 0) for x in range(-7, 8)] + [(x, -1) for x in (-7, -6, 6, 7)] + [(x, -2) for x in (-6, -5, 5, 6)] + [(x, -3) for x in range(-4, 5)] + [(x, y) for x in (-2, 2) for y in (1, 2, 3)] + [(x, 4) for x in range(-2, 3)]: im[y0 + y, x0 + x] = rgb('#c0a0ff')
    for x in range(W):                                                      # sunken ring: dark lip at the back, light lip in front, grass hanging in
        k = r.choice((0, 1, 2, 3))
        c = np.nonzero(ring[:, x])[0]
        if len(c):
            a, b = c.min(), c.max(); im[a:a + 5, x] = rgb('#3c3040'); im[a + 5:a + 8, x] = E[0]; im[max(0, a - 1):a + k, x] = pal[2]; im[b - k:b + 1, x] = pal[2]; im[b - k, x] = rgb('#86bf85')
    for _ in range(1500):
        x, y = r.randrange(W - 3), r.randrange(4, H)
        if not ring[y, x]:
            for a in range(r.choice((2, 3))): im[y - a, x] = pal[3 if r.random() < .5 else 0]
    W, H = keep; return Image.fromarray(im)
def R(*a): return [rgb(c) for c in a]
STONE_ = R('#6c5c74', '#8f7f96', '#b4a4ba', '#d8cbdc')
