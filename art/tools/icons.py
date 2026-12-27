"""Skill and item icons, 28x28 each, one row. Order = NAMES."""
import math
import numpy as np
from PIL import Image
import fx, mobs
from hero_act import Pic, WOOD, STEEL, GOLD
from hero_kit import KIT
NAMES = ['attack', 'bash', 's_bash', 's_whirl', 's_taunt', 'm_bolt', 'm_nova', 'm_thunder', 'a_double', 'a_rain', 'a_leap', 'g_double', 'g_hide', 'g_steal',
         'c_heal', 'c_bless', 'c_holy', 'sm_sprite', 'sm_bind', 'sm_recall', 'pot', 'gold', 'atk_fist', 'atk_dagger', 'atk_mace', 'atk_staff', 'atk_bow']
BG = dict(attack='#5a4256', bash='#6a5446', s='#4a5878', m='#38427f', a='#3c6a48', g='#443a63', c='#96793f', sm='#4d3b85', pot='#5a4256', gold='#5a4256')
N = 28
def bg(k): return BG['attack'] if k.startswith('atk_') else BG.get(k) or BG[k.split('_')[0]]
def crop(im, x, y): return im.crop((x, y, x + N, y + N))
def arrow(p, x, y, deg, L=16):
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg)); q = {}
    for i in range(L):
        q[round(x + c * i), round(y + n * i)] = WOOD[2]
        if i > L - 5:
            for s in range(-(L - i) // 2, (L - i) // 2 + 1): q[round(x + c * i - n * s), round(y + n * i + c * s)] = STEEL[3 if s < 0 else 2]
        if i < 4: q[round(x + c * i - n * 2), round(y + n * i + c * 2)] = q[round(x + c * i + n * 2), round(y + n * i - c * 2)] = (240, 110, 90)
    p.part(q)
def draw(k):
    p = Pic(); F = lambda kind, i, x=18, y=54: crop(fx.frame(kind, i), x, y)
    if k == 'attack': p.sword((7, 21), -45, 23)
    elif k == 'atk_dagger': p.sword((9, 19), -45, 15)
    elif k == 'atk_mace': p.mace((7, 21), -45, 16)
    elif k == 'atk_staff': p.staff((13, 15), -50, 8, 13, KIT['magician']['orb'])
    elif k == 'atk_bow': p.bow((19, 9), -45, (9, 19), 13)
    elif k == 'atk_fist':
        for a in range(3): p.smear((12, 14), -40 + a * 40, -12 + a * 40, 10, 12, 1)
        p.part({(x, y): (255, 231, 212) if x + y < 22 else (251, 214, 180) if x + y < 29 else (237, 169, 143) for x in range(6, 19) for y in range(8, 21) if ((x - 12) / 6.4) ** 4 + ((y - 14) / 6.4) ** 4 <= 1})
        p.part({(x, y): (207, 127, 108) for x in (10, 13, 16) for y in range(8, 14)}, None)
    elif k == 'bash': return F('hit', 1)
    elif k == 's_bash': p.sword((7, 21), -45, 23); p.star(19, 9, 6)
    elif k == 's_whirl': p.smear((14, 14), 200, 520, 6, 12, .7); p.sword((8, 18), -20, 17)
    elif k == 's_taunt':
        for r, c in ((11, (240, 145, 90)), (7, (255, 215, 106)), (3, (255, 255, 255))):
            p.part({(x, y): c for x in range(N) for y in range(N) if r - 1.6 <= math.hypot(x - 7, y - 14) <= r and x > 7}, None)
        p.part({(x, y): GOLD[1] if y < 14 else GOLD[0] for x in range(3, 9) for y in range(N) if abs(y - 14) <= 1 + (x - 3) * .7})
    elif k == 'm_bolt': return F('fire', 2, 18, 54)
    elif k == 'm_nova': return F('ice', 2, 18, 57)
    elif k == 'm_thunder': return F('bolt', 1, 18, 60)
    elif k == 'a_double': arrow(p, 4, 18, -30, 19); arrow(p, 6, 24, -30, 19)
    elif k == 'a_rain':
        for x, y in ((20, 1), (12, 4), (24, 10)): arrow(p, x, y, 112, 15)
    elif k == 'a_leap':
        im = crop(fx.frame('puff', 1), 18, 52); a = Pic(); a.part({(x, y): (238, 255, 210) for x in range(N) for y in range(N) if (abs(y - 12) <= 2 and 11 <= x <= 22) or (x < 12 and abs(y - 12) <= x - 4)}); im.alpha_composite(crop(Image.fromarray(a.a), 0, 0)); return im
    elif k == 'g_double': p.sword((6, 22), -52, 20); p.sword((13, 24), -38, 18)
    elif k == 'g_hide':
        p.part({(x, y): (143, 128, 181) if x < 12 else (100, 87, 138) for x in range(N) for y in range(N) if math.hypot((x - 14) / 9, (y - 13) / 10) <= 1 and y < 21 + (x % 4 < 2) * 2})
        p.part({(x, y): (37, 31, 58) for x in range(9, 21) for y in range(9, 17)}, None); p.part({(11, 12): (255, 240, 168), (12, 12): (255, 240, 168), (17, 12): (255, 240, 168), (18, 12): (255, 240, 168)}, None)
    elif k in ('g_steal', 'gold'):
        for x, y in (((9, 18), (18, 19), (14, 10)) if k == 'g_steal' else ((14, 14),)):
            r = 5.4 if k == 'g_steal' else 9
            p.part({(a, b): (255, 242, 180) if a + b < x + y - r * .7 else (255, 215, 106) if a + b < x + y + r * .5 else (222, 164, 72) for a in range(N) for b in range(N) if math.hypot(a - x, b - y) <= r})
            p.part({(x, y + d): (140, 88, 44) for d in range(-2, 3)}, None)
    elif k == 'c_heal':
        p.part({(x, y): (255, 255, 255) if x + y < 22 else (168, 255, 192) if x + y < 32 else (79, 201, 122) for x in range(N) for y in range(N) if (abs(x - 14) <= 3 and abs(y - 14) <= 9) or (abs(y - 14) <= 3 and abs(x - 14) <= 9)})
    elif k == 'c_bless':
        for i in range(8): a = i * .785; p.part({(round(14 + math.cos(a) * r), round(14 + math.sin(a) * r)): (255, 242, 180) for r in (9, 10, 11)}, None)
        p.part({(x, y): (255, 255, 255) if x + y < 25 else (255, 215, 106) for x in range(N) for y in range(N) if math.hypot(x - 14, y - 14) <= 5.6})
    elif k == 'c_holy': return F('holy', 2, 18, 58)
    elif k == 'sm_sprite': return crop(mobs.spirit(0), 18, 29)
    elif k == 'sm_bind':
        for cx, cy in ((10, 11), (17, 17)): p.part({(x, y): (210, 255, 240) if y < cy else (95, 216, 196) for x in range(N) for y in range(N) if 3.6 <= math.hypot((x - cx) * .9, y - cy) <= 6})
    elif k == 'sm_recall':
        p.part({(x, y): (210, 255, 240) if y < 12 else (95, 216, 196) for x in range(N) for y in range(N) if 6 <= math.hypot(x - 14, y - 14) <= 9 and not (x > 14 and 7 < y < 14)})
        p.part({(x, y): (255, 255, 255) for x in range(14, 27) for y in range(9, 16) if abs(x - 21) <= 15 - y - 0}, )
    elif k == 'pot':
        p.part({(x, y): (255, 214, 214) if x < 11 and y < 19 else (240, 100, 110) if x + y < 36 else (190, 58, 86) for x in range(N) for y in range(N) if math.hypot(x - 14, y - 17) <= 7.6 and y > 12})
        p.part({(x, y): (226, 240, 250) if x < 13 else (170, 196, 220) for x in range(11, 18) for y in range(7, 13)}); p.part({(x, y): WOOD[1] for x in range(11, 18) for y in range(4, 7)})
    return crop(Image.fromarray(p.a), 0, 0)
def sheet():
    s = Image.new('RGBA', (N * len(NAMES), N))
    for i, k in enumerate(NAMES):
        c = tuple(int(bg(k)[j:j + 2], 16) for j in (1, 3, 5)); t = Image.new('RGBA', (N, N), c + (255,)); a = np.array(t)
        a[:2, :, :3] = np.minimum(255, a[:2, :, :3].astype(int) + 34); a[-3:, :, :3] = a[-3:, :, :3] * .7; t = Image.fromarray(a); t.alpha_composite(draw(k)); s.paste(t, (i * N, 0))
    return s
