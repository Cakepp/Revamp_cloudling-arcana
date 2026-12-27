"""Mushroom king, boss of the party quest: the normal mushroom drawn 2.6 times as big (cells 128x128, foot at (64, 117), same 22 frames)."""
from PIL import Image
import mobs
mobs.CAPS['king'] = dict(r=['#a85a1c', '#d9822b', '#ffb03b', '#ffcb6e', '#ffffff'], ol='#5c3312')
CR = ["..3......3......3..", ".323....343....323.", ".323....343....323.", "..22...33433...22..", "..322.3222223.322..", "..3222222222222222.", "..3222222222222221.", "..3211222112221121.", "..2111111111111110.", "..1000000000000000."]
def crown(cx, y):
    cv = mobs.Cv()
    for j, row in enumerate(CR):
        for i, ch in enumerate(row):
            if ch != '.':
                for a in (0, 1):
                    c = mobs.GOLD[min(3, int(ch))] if ch != '4' else '#ff7894'; cv.put(cx - 19 + i * 2 + a, y - 14 + j * 2, c, '#4a2a18'); cv.put(cx - 19 + i * 2 + a, y - 13 + j * 2, c, '#4a2a18')
    for x, c in ((-9, '#e0486a'), (0, '#5fb8e8'), (9, '#e0486a')):
        for a in range(-2, 2):
            for b in range(-2, 2):
                if (a, b) not in ((-2, -2), (1, 1), (-2, 1), (1, -2)): cv.put(cx + x + a, y - 1 + b, '#ffffff' if (a, b) == (-1, -1) else c, '#4a2a18')
    return cv
def sheet():
    keep = mobs.C, mobs.FX, mobs.FY, mobs.crown; mobs.C, mobs.FX, mobs.FY, mobs.crown = 128, 64, 117, crown
    s = Image.new('RGBA', (128 * 22, 128))
    for k, im in enumerate(mobs.row(lambda k: mobs.mush(k, 'king', 3.1))): s.paste(im, (k * 128, 0))
    mobs.C, mobs.FX, mobs.FY, mobs.crown = keep; return s
