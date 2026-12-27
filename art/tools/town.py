"""Props drawn by code for depth: mushroom cottages, notice board, purple gate, grassy hills, swaying grass, clouds. props() -> {name: picture}."""
import math, random
import numpy as np
from PIL import Image
def rgb(h): return tuple(int(h[i:i+2], 16) for i in (1, 3, 5))
def R(*a): return [rgb(c) for c in a]
OL = rgb('#33202a')
ROCK = R('#4c4048', '#6b5a5a', '#8c7870', '#ab9684', '#c9b69c'); GRASS = R('#4f7f3c', '#6d9e4c', '#7dab54', '#92bb5b', '#b2d272'); WOODS = R('#23503f', '#3c7358', '#478563', '#58986c', '#86bf85')
WOOD = R('#4a2f28', '#6c4334', '#935f42', '#ba8356', '#deb07a'); GLASS = R('#e08a3a', '#ffc65c', '#ffe99a', '#fffbe0'); WALL = R('#a8927e', '#ccb79a', '#ead9b8', '#fbf0d4', '#fff9e8')

class Pic:
    def __init__(s, w, h): s.w, s.h, s.a = w, h, np.zeros((h, w, 4), np.uint8)
    def put(s, x, y, c):
        if 0 <= x < s.w and 0 <= y < s.h: s.a[int(y), int(x)] = (*c, 255)
    def part(s, px, ol=OL):
        """px {(x, y): colour}; its own dark outline is laid under it."""
        if ol:
            for x, y in px:
                for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (x + a, y + b) not in px: s.put(x + a, y + b, ol)
        for (x, y), c in px.items(): s.put(x, y, c)
    def im(s): i = Image.fromarray(s.a); return i.crop(i.getbbox())

def stones(x, y, sw=15, sh=9, seed=0):
    """Tone 0-4 of a rounded stone wall at pixel x, y."""
    j = math.floor(y / sh); o = (j % 2) * sw // 2 + (j * 7 + seed) % 5; i = math.floor((x + o) / sw); u = (x + o - i * sw - sw / 2 + .5) / (sw / 2 - .6); v = (y - j * sh - sh / 2 + .5) / (sh / 2 - .3)
    if abs(u) ** 2.8 + abs(v) ** 2.8 > 1: return 0
    q = u * .5 + v; b = (i * 13 + j * 29 + seed) % 4 == 0; return max(1, min(4, (3 if q < -.55 else 2 if q < .45 else 1) + (b and q < .2)))

def hill(rx, h, pal, seed):
    """Round hill with a stone side and a grass top. Foot = middle of the base."""
    r = random.Random(seed); p = Pic(rx * 2 + 20, rx + h + 40); cx, cy = rx + 10, rx // 2 + h + 20; ry = rx * .5; px = {}
    f = lambda x: math.sqrt(max(0, 1 - ((x + .5 - cx) / rx) ** 2)); wob = [r.choice((0, 1, 2, 2, 3, 5)) for _ in range(p.w)]
    for x in range(cx - rx, cx + rx):
        lo = cy + ry * f(x); top = cy - h + ry * f(x) * 1.0
        for y in range(round(top), round(lo)):
            t = stones(x + round(6 * math.asin(max(-1, min(1, (x - cx) / rx)))), y - round(ry * f(x)), 14, 9, seed); k = (x - cx) / rx
            if k > .45 and t > 0: t -= 1
            if k > .8 and t > 1: t -= 1
            if y > lo - 5 and t > 0: t = max(0, t - 1)
            px[x, y] = ROCK[t]
        for y in range(round(cy - h - ry * f(x)), round(top) + wob[x] + 1):                      # grass top hangs over the edge
            d = math.hypot((x + .5 - cx) / rx, (y - cy + h) / ry); px[x, y] = pal[4 if d > .9 and y < cy - h and x < cx + rx * .3 else 0 if y >= top + wob[x] - 1 else 1 if y > top - 3 else 3 if (x - cx) / rx + (y - cy + h) / ry < -.45 else 2]
    p.part(px, rgb('#2e2a34'))
    for _ in range(rx):                                                                        # blades and flowers on top
        a, d = r.random() * 6.283, math.sqrt(r.random()) * .8; x, y = round(cx + math.cos(a) * rx * d), round(cy - h + math.sin(a) * ry * d)
        if r.random() < .25:
            c = r.choice(R('#fff6e6', '#ffd2dc', '#ffe07a', '#d6c8ff'))
            for a, b in ((0, -1), (-1, 0), (1, 0), (0, 1)): p.put(x + a, y + b, c)
            p.put(x, y, rgb('#f0a63c'))
        else:
            for a, b in ((0, 0), (1, -1), (1, -2), (3, 0), (4, -1)): p.put(x + a, y + b, pal[4 if b < 0 else 0])
    for _ in range(rx // 6):                                                                   # moss on the stones
        a = r.uniform(.3, 2.8); x, y = round(cx + math.cos(a) * rx * .95), round(cy + math.sin(a) * ry - r.randint(3, h - 6))
        for a, b in ((0, 0), (1, 0), (2, 0), (1, 1), (0, -1), (1, -1), (-1, 0)): 
            if (x + a, y + b) in px: p.put(x + a, y + b, pal[1 if b > 0 else 3])
    q = Image.fromarray(p.a); b = q.getbbox(); return q.crop(b), (cx - b[0], cy - b[1])

ROOF = {'red': R('#7c2b38', '#a93f45', '#d85f58', '#f08a74', '#ffc0a4'), 'blue': R('#2f4a7c', '#4669a8', '#6690d0', '#92b8ea', '#cfe4fb'), 'plum': R('#4c3480', '#6b4dab', '#9071d2', '#b59cec', '#e0d2ff')}
def cottage(pal, W=58, seed=1):
    """Round mushroom house: plaster stem with timber, door and windows, a big cap of scalloped shingles."""
    p = Pic(W * 2 + 30, 150); cx, base = W + 15, 140; w = round(W * .72); H = 52; C = ROOF[pal]
    wall = {}
    for y in range(base - H, base):
        v = (y - base + H) / H; hw = w - 3 + 3 * abs(v - .5) * 2; drop = 0
        for x in range(round(cx - hw), round(cx + hw)):
            u = (x + .5 - cx) / hw; bow = round(6 * math.sqrt(max(0, 1 - u * u)))                  # curved foot = a round building
            yy = y + bow - 6; q = u * 1.1 + .1; t = 1 if q > .75 else 2 if q > .35 else 3 if q > -.72 else 4
            if yy < base - H + 12: t = max(0, t - 1)
            wall[x, yy] = WALL[t]
            if v > .82: wall[x, yy] = ROCK[max(0, min(4, stones(x, yy - bow, 11, 6, seed) + (1 if u < .3 else 0)))]
    p.part(wall)
    def beam(u, y0, y1):
        x = round(cx + u * w); bow = round(6 * math.sqrt(1 - u * u)) - 6; p.part({(x + a, y + bow): WOOD[3 if a == 0 else 2 if a < 3 else 1] for a in range(4) for y in range(y0, y1)})
    for u in (-.93, -.42, .36, .84): beam(u, base - H + 6, base - 9)
    # door
    d = {}
    for x in range(-11, 11):
        for y in range(-31, 0):
            if y < -20 and math.hypot((x + .5) / 11, (y + 20) / 11) > 1: continue
            d[cx - 1 + x, base + y] = WOOD[1 if (x + 11) % 5 == 4 else 3 if (x + 11) % 5 == 0 else 2]
    p.part({(x + a, y + b): ROCK[3 if a < 0 else 2] for x, y in d for a in (-2, 0, 2) for b in (-2, 0) if y + b < base}); p.part(d)
    p.part({(cx + 5 + a, base - 13 + b): GLASS[1] for a in (0, 1) for b in (0, 1)}); p.part({(cx - 4 + a, base - 25 + b): GLASS[2 if a + b < 3 else 1] for a in range(6) for b in range(5)})
    p.part({(cx - 15 + a, base + b): ROCK[4 if b == 0 else 3 if b == 1 else 2] for a in range(28) for b in range(4)})
    for sx in (-1, 1):                                                                         # round windows with a flower box
        X, Y = round(cx + sx * w * .64), base - 27; q = {}
        for x in range(-9, 10):
            for y in range(-9, 10):
                if math.hypot(x, y) <= 8.6: q[X + x, Y + y] = WOOD[3 if x + y < -4 else 2]
        p.part(q); p.part({(X + x, Y + y): GLASS[3 if x + y < -5 else 2 if x + y < 1 else 1] for x in range(-6, 7) for y in range(-6, 7) if math.hypot(x, y) <= 6}, WOOD[0])
        for a in range(-6, 7): p.put(X + a, Y, WOOD[1]); p.put(X, Y + a, WOOD[1])
        p.part({(X + a, Y + 11 + b): WOOD[3 if b == 0 else 2] for a in range(-9, 10) for b in range(4)})
        for i, a in enumerate(range(-8, 9, 4)):
            c = R('#ff9cb5', '#fff3d6', '#ff6b6b', '#c0a0ff')[(i + seed) % 4]; p.put(X + a - 1, Y + 10, GRASS[1]); p.put(X + a + 1, Y + 10, GRASS[2])
            for k, l in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)): p.put(X + a + k, Y + 8 + l, c)
    ch = {(cx + round(W * .42) + a, base - H - 46 + b): ROCK[max(1, stones(a + 3, b, 7, 6, seed))] for a in range(12) for b in range(30)}; p.part(ch); p.part({(cx + round(W * .42) - 2 + a, base - H - 49 + b): ROCK[4 if a < 6 and b < 2 else 2] for a in range(16) for b in range(4)})
    # cap
    top, bot = base - H - 44, base - H + 14; cap = {}; n = bot - top
    for y in range(top, bot + 9):
        v = min(1, (y - top + .5) / n); hw = W * (1 - (1 - v) ** 2.5) ** (1 / 2.1)
        for x in range(round(cx - hw), round(cx + hw)):
            u = (x + .5 - cx) / W; edge = bot + 8 * math.sqrt(max(0, 1 - u * u)) - 8 + 4
            if y > edge: continue
            yy = y - 7 * math.sqrt(max(0, 1 - u * u)) * v; row = math.floor(yy / 7); a = math.asin(max(-.999, min(.999, (x + .5 - cx) / hw))) * hw * .9 + (row % 2) * 5
            f = (a % 10) - 5; g = yy % 7; lip = g > 5.6 - abs(f) ** 2 * .13                      # scalloped shingles
            q = .8 * u + .75 * (v - .5); t = 1 if q > .52 else 2 if q > -.08 else 3
            if g < 1.4 and abs(f) < 3.6 and q < .4: t = min(4, t + 1)
            if lip: t = max(0, t - 1)
            if y > edge - 3: t = 0 if y > edge - 1.4 else 1
            cap[x, y] = C[t]
    p.part(cap)
    for u, v, rr in ((-.42, .40, 9), (.18, .22, 7), (.55, .62, 8), (-.05, .70, 7), (-.78, .82, 6)):   # pale spots
        X, Y = cx + u * W, top + v * n
        for (x, y) in cap:
            z = math.hypot((x + .5 - X) / rr, (y + .5 - Y) / rr / .72)
            if z <= 1: p.put(x, y, rgb('#fff9ee') if z < .8 and (x - X) + (y - Y) < rr * .5 else rgb('#ecd6c8'))
    q = Image.fromarray(p.a); b = q.getbbox(); return q.crop(b), (cx - b[0], base - 5 - b[1])

def board():
    p = Pic(60, 60); 
    for x in (10, 41): p.part({(x + a, y): WOOD[3 if a == 0 else 2 if a < 3 else 1] for a in range(4) for y in range(16, 54)})
    p.part({(x, y): WOOD[4 if y == 12 else 3 if (y - 12) % 8 < 2 else 1 if (y - 12) % 8 == 7 else 2] for x in range(7, 48) for y in range(12, 37)})
    r = {}
    for x in range(3, 52):
        for y in range(4 + abs(x - 27) // 5, 10 + abs(x - 27) // 5): r[x, y] = ROOF['red'][3 if y < 6 + abs(x - 27) // 5 else 2 if x < 34 else 1]
    p.part(r)
    for x, y, w, h, c in ((11, 16, 11, 14, '#fff3d6'), (24, 15, 9, 10, '#ffe6b0'), (35, 17, 10, 13, '#fff9e8'), (25, 27, 8, 7, '#d9ecff')):
        p.part({(x + a, y + b): rgb(c) for a in range(w) for b in range(h)}, WOOD[0]); p.put(x + w // 2, y, rgb('#d8504f')); p.put(x + w // 2, y + 1, rgb('#a93649'))
        for b in range(3, h - 2, 3):
            for a in range(2, w - 2 - (b % 2)): p.put(x + a, y + b, rgb('#b09a80'))
    q = Image.fromarray(p.a); b = q.getbbox(); return q.crop(b), (27 - b[0], 52 - b[1])

def gate():
    """Stone arch with a swirl of purple light."""
    p = Pic(90, 100); cx, base = 45, 92; V = R('#3b2470', '#5e3fae', '#8d68e0', '#bfa0ff', '#efe4ff'); a = {}
    for x in range(-31, 32):
        for y in range(-80, 0):
            d = math.hypot(x, (y + 46) / 1.12) if y < -46 else abs(x)
            if d <= 30:
                if d >= 20: t = stones(x if y >= -46 else round(math.atan2(y + 46, x) * 26), y if y >= -46 else round(d), 10, 9 if y >= -46 else 10, 3); a[cx + x, base + y] = ROCK[max(0, min(4, t - (x > 24)))]
    port = {}
    for x in range(-20, 21):
        for y in range(-70, 0):
            d = math.hypot(x, (y + 46) / 1.12) if y < -46 else abs(x)
            if d < 20.5: th = math.atan2(y + 38, x * 1.7); rr = math.hypot(x * 1.7, y + 38); q = math.sin(th * 2 + rr * .22); port[cx + x, base + y] = V[4 if rr < 5 else 3 if q > .72 else 2 if q > .1 else 1 if q > -.6 else 0]
    p.part(port); p.part(a)
    for x, y in ((-26, -30), (-24, -60), (25, -44), (23, -12)):
        for i, j in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (1, 1)): p.put(cx + x + i, base + y + j, GRASS[3 if j < 0 else 1])
    p.part({(cx + x, base - 82 + y): V[4 if x + y < -1 else 3 if x + y < 2 else 2] for x in range(-5, 6) for y in range(-6, 7) if abs(x) / 5 + abs(y) / 6.5 <= 1})
    q = Image.fromarray(p.a); b = q.getbbox(); return q.crop(b), (cx - b[0], base - 2 - b[1])

def tufts():
    """16x14 cells: 3 sway frames for 4 kinds (meadow, meadow with flower, forest, forest fern). Foot (8, 13)."""
    o = Image.new('RGBA', (48, 56))
    for k in range(4):
        pal = (GRASS, WOODS)[k // 2]
        for f in range(3):
            p = Pic(16, 14); r = random.Random(k * 3 + 1); s = f - 1
            for b in range(6 if k % 2 == 0 else 5):
                x0 = 3 + b * 2; h = r.randint(5, 10); lean = (b - 2.5) * .5 + s * .9
                for y in range(h):
                    u = y / h; x = round(x0 + lean * u * u * 2.2); p.put(x, 13 - y, pal[0 if u < .12 else 2 if u < .6 else 4 if b % 2 else 3])
                    if .15 < u < .5: p.put(x + 1, 13 - y, pal[1])
                if k % 2 and b in (1, 3):
                    c = R('#fff6e6', '#ffd2dc')[b // 3] if k < 2 else R('#e7dcff', '#bfe8ff')[b // 3]
                    for i, j in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)): p.put(x + i, 13 - h + j, c)
                    p.put(x, 13 - h, rgb('#f0a63c'))
            o.paste(Image.fromarray(p.a), (f * 16, k * 14))
    return o

def clouds():
    """Sideways-repeating strip of soft clouds seen below the island."""
    W, H = 512, 150; r = random.Random(9); a = np.zeros((H, W, 4), np.uint8); C = R('#9fc0ee', '#c3daf7', '#e4f0fd', '#ffffff')
    for cy, n, z in ((40, 5, .6), (84, 5, .9), (132, 6, 1.25)):
        for i in range(n):
            X = (i + r.random() * .6) * W / n
            for q in range(6):
                bx, by, br = X + (q - 2.5) * 13 * z, cy + abs(q - 2.5) * 2.6 * z, (15 - abs(q - 2.5) * 3.2) * z
                for y in range(int(by - br), int(by + br) + 1):
                    for x in range(int(bx - br), int(bx + br) + 1):
                        if 0 <= y < H and math.hypot(x - bx, y - by) <= br and y < cy + 7 * z: v = ((x - bx) * .5 + (y - by)) / br; a[y, x % W] = (*C[3 if v < -.35 else 2 if v < .25 else 1 if y < cy + 3 * z else 0], 255)
    return Image.fromarray(a)

def shade():
    """Repeating patch of cloud shadow (alpha only, soft pixel edge)."""
    rng = np.random.default_rng(4); n = 384; a = np.zeros((n, n))
    for s, w in ((128, 1), (64, .5), (32, .22)):
        k = n // s; g = rng.random((k, k)); t = np.arange(n) / s; i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); X = lambda j: g[j % k]
        r0 = X(i)[:, i % k] * (1 - f) + X(i)[:, (i + 1) % k] * f; r1 = X(i + 1)[:, i % k] * (1 - f) + X(i + 1)[:, (i + 1) % k] * f; a += w * (r0 * (1 - f)[:, None] + r1 * f[:, None])
    a = a[::2] / 1.72; o = np.zeros((n // 2, n, 4), np.uint8); yy, xx = np.mgrid[0:n // 2, 0:n]; o[(a > .56) | ((a > .535) & ((xx + yy) % 2 == 0))] = (*rgb('#20304a'), 255)
    return Image.fromarray(o)

def crystal():
    """Card crystal to protect in the party quest, 3 frames of glow, 40x64 each, foot (20, 60)."""
    o = Image.new('RGBA', (120, 64)); V = R('#4a3288', '#7150bd', '#9d7be4', '#cdb4fa', '#f4ecff')
    for f in range(3):
        p = Pic(40, 64)
        for x, y, w, h in ((-8, 0, 5, 24), (9, 1, 5, 20), (0, 3, 9, 48)):
            q = {}
            for j in range(h):
                v = j / h; hw = w * (min(1, v / .25) if v < .25 else 1 if v < .85 else 1 - (v - .85) * 1.6)
                for i in range(-round(hw), round(hw) + 1): u = i / w; q[20 + x + i, 58 + y - h + j] = V[min(4, (3 if u < -.35 else 2 if u < .3 else 1) + (1 if (j + i + f * 9) % 27 < 5 else 0))]
            p.part(q, rgb('#33265c'))
        o.paste(Image.fromarray(p.a), (f * 40, 0))
    return o

ANCHOR = {}
def props():
    o = {}
    for n, v in (('hill_a', hill(52, 34, GRASS, 1)), ('hill_b', hill(30, 22, GRASS, 2)), ('hill_c', hill(46, 38, WOODS, 3)), ('hill_d', hill(28, 24, WOODS, 4)), ('house_red', cottage('red', 58, 1)), ('house_blue', cottage('blue', 52, 2)), ('house_plum', cottage('plum', 48, 3)), ('board', board()), ('gate', gate())):
        o[n], ANCHOR[n] = v
    return o
if __name__ == '__main__':
    import sys, king
    P = props(); print(ANCHOR, {k: v.size for k, v in P.items()}); im = Image.new('RGBA', (900, 560), (134, 176, 92, 255)); x = y = 0; mh = 0
    for v in P.values():
        if x + v.width > 900: x = 0; y += mh + 6; mh = 0
        im.alpha_composite(v, (x, y)); x += v.width + 6; mh = max(mh, v.height)
    k = king.sheet()
    for i, f in enumerate((0, 4, 8, 10, 13, 16, 18)): im.alpha_composite(k.crop((f * 128, 0, f * 128 + 128, 128)), (i * 124, 300))
    im.alpha_composite(tufts().resize((144, 168), 0), (0, 420)); c = clouds(); im.paste((111, 151, 221, 255), (150, 420, 662, 560)); im.alpha_composite(c, (150, 412)); im.resize((1800, 1120), 0).save(sys.argv[1])
