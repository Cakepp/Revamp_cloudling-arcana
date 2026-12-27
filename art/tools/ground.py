"""Meadow ground for the sample: three soft greens with grass-blade edges, tufts, flowers and a dirt path. 768x512."""
import math, random
import numpy as np
from PIL import Image
W, H = 768, 512
G = ['#6d9e4c', '#7dab54', '#92bb5b']            # shade, base, sun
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
def path_y(x): return 300 + 46 * math.sin(x / 118) - x * .10
def build():
    rng = np.random.default_rng(11); r = random.Random(5)
    n = noise(rng, 96, 44) * .72 + noise(rng, 30, 15) * .28
    z = np.where(n < .42, 0, np.where(n > .62, 2, 1))
    wob = noise(rng, 26, 14)
    dirt = np.zeros((H, W), bool)
    for x in range(W):
        c = path_y(x)
        a, b = int(c - 15 - 9 * wob[int(c) - 15, x]), int(c + 15 + 9 * wob[min(H - 1, int(c) + 15), x])
        dirt[a:b, x] = True
    # blades: the lighter/greener area grows 1-3px up over whatever is behind it
    lay = np.where(dirt, -1, z)
    out = lay.copy()
    for x in range(W):
        k = r.choice((0, 0, 1, 2, 3))
        for y in range(1, H):
            if lay[y, x] != lay[y - 1, x] and lay[y, x] >= 0: out[max(0, y - k):y, x] = lay[y, x]
    im = np.zeros((H, W, 3), np.uint8)
    for i, c in enumerate(G): im[out == i] = rgb(c)
    dd = out == -1; im[dd] = rgb(D[1])
    m = noise(rng, 22, 8); im[dd & (m > .66)] = rgb(D[2]); im[dd & (m < .27)] = rgb(D[0])
    for x in range(W):                               # shaded lip where grass meets dirt
        for y in range(1, H - 1):
            if dd[y, x] and not dd[y - 1, x]: im[y, x] = rgb(D[3])
    def put(x, y, c):
        if 0 <= x < W and 0 <= y < H: im[y, x] = rgb(c)
    for _ in range(W * H // 330):                    # loose blades
        x, y = r.randrange(W), r.randrange(4, H)
        if out[y, x] < 0:
            if r.random() < .25: put(x, y, D[2]); put(x + 1, y, D[2]); put(x, y + 1, D[3]); put(x + 1, y + 1, D[3])
            continue
        c = r.choice(BL[:2]); h = r.choice((2, 2, 3))
        for a in range(h): put(x + (a == h - 1 and r.random() < .5), y - a, c)
    for _ in range(W * H // 3600):                   # tufts and tiny flowers
        x, y = r.randrange(6, W - 6), r.randrange(6, H - 6)
        if (out[y - 4:y + 3, x - 4:x + 6] < 0).any(): continue
        if r.random() < .55:
            for a, b in ((0, 0), (1, -1), (1, -2), (2, 0), (3, -1), (3, -2), (3, -3), (4, 0), (5, -1), (6, -2)): put(x + a, y + b, BL[2] if b < -1 else BL[1])
            for a in range(1, 5): put(x + a, y + 1, BL[0])
        else:
            pc = r.choice(('#fff6e6', '#ffd2dc', '#ffe07a')); 
            for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1)): put(x + a, y + b, pc)
            put(x, y, '#f0a63c' if pc != '#ffe07a' else '#d9762e'); put(x, y + 2, BL[0]); put(x + 1, y + 3, BL[0])
    return Image.fromarray(im)
