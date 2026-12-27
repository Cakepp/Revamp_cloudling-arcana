"""Draws every picture of the game: python3 art/tools/build.py   (needs Pillow + numpy, about 15 s)
Writes game/assets/*.png and the stills in docs/img. Then run: node tools/pack.js  to make the one-file test page."""
import os, sys
from multiprocessing import Pool
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mobs, ground, fx, icons, hero_act, hero_kit
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
P = lambda *a: os.path.join(ROOT, *a)
PROPS = ['bush', 'bush_blue', 'bush_pink', 'sapling', 'signpost', 'tree_pink', 'tree_round', 'tree_tall', 'stall', 'street_lamp', 'barrel', 'crates',
         'crate_apples', 'sacks', 'cart', 'pot_flowers', 'parasol_table', 'bench_s']
def small(im, n=48):
    """Few flat colours per picture: crisp pixels, small file."""
    a = im.convert('RGBA').split()[3].point(lambda v: 255 if v > 127 else 0)
    q = im.convert('RGB').quantize(n, dither=Image.Dither.NONE).convert('RGBA'); q.putalpha(a); return q
def save(im, path):
    """Palette PNG, colours unchanged (index 0 = clear)."""
    im = im.convert('RGBA'); b = im.tobytes(); px = [tuple(b[i:i + 4]) for i in range(0, len(b), 4)]; cols = sorted({p[:3] for p in px if p[3]})
    if len(cols) < 256:
        ix = {c: i + 1 for i, c in enumerate(cols)}; o = Image.new('P', im.size); o.putdata([ix[p[:3]] if p[3] else 0 for p in px])
        o.putpalette([0, 0, 0] + [v for c in cols for v in c]); o.save(P(path), optimize=True, transparency=0)
    else: im.save(P(path), optimize=True)
def hero_job(a):
    job, hair, sh = a; s = hero_act.sheet(hero_kit.Kit(job, hair, bool(sh))); save(s, f'game/assets/hero/{job}_{hair}_{sh}.png'); return a, s
def big_mushroom(pal, z): 
    im = mobs.mush(0, pal, z, False); return im.crop(im.getbbox())
def main():
    for d in ('game/assets/props', 'game/assets/hero', 'docs/img'): os.makedirs(P(d), exist_ok=True)
    save(mobs.sheet(), 'game/assets/mobs.png'); save(fx.sheet(), 'game/assets/fx.png'); save(icons.sheet(), 'game/assets/icons.png'); ground.build().save(P('game/assets/ground.png'), optimize=True)
    for p in PROPS: save(small(Image.open(P('art/ref/props', p + '.png'))), f'game/assets/props/{p}.png')
    for n, im in (('rock_a', mobs.rock(True)), ('rock_b', mobs.rock(False)), ('shroom_red', big_mushroom('red', 1.9)), ('shroom_violet', big_mushroom('violet', 1.6))):
        im = im.crop(im.getbbox()); save(im, f'game/assets/props/{n}.png')
    jobs = [(j, h, s) for j in hero_kit.KIT for h in hero_kit.HAIRS for s in (0, 1)]
    with Pool() as pool: made = dict(pool.map(hero_job, jobs))
    # stills for the docs
    bg = lambda w, h: Image.new('RGBA', (w, h), (134, 176, 92, 255))
    b = bg(64 * 7, 64 * 4)
    for y, h in enumerate(hero_kit.HAIRS):
        for x, j in enumerate(hero_kit.KIT): b.alpha_composite(made[j, h, y % 2].crop((640, 0, 704, 64)), (x * 64, y * 64))
    b.resize((b.width * 4, b.height * 4), 0).convert('RGB').save(P('docs/img/classes.png'), optimize=True)
    b = bg(64 * 12, 64 * 7)
    for y, j in enumerate(hero_kit.KIT): b.alpha_composite(made[j, 'bob', 0].crop((704, 0, 704 + 768, 64)), (0, y * 64))
    b.resize((b.width * 2, b.height * 2), 0).convert('RGB').save(P('docs/img/attack-cast.png'), optimize=True)
    m = mobs.sheet(); b = bg(64 * 10, 64 * 8)
    for r in range(8):
        for i, k in enumerate((0, 3, 9, 10, 12, 15, 16, 18, 19, 20)): b.alpha_composite(m.crop((k * 64, r * 64, k * 64 + 64, r * 64 + 64)), (i * 64, r * 64))
    b.resize((b.width * 2, b.height * 2), 0).convert('RGB').save(P('docs/img/mobs.png'), optimize=True)
if __name__ == '__main__': main()
