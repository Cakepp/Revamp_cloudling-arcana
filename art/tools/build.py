"""Builds the sample page: python3 art/tools/build.py   (needs Pillow + numpy)
Writes game/assets/*.png, docs/img/*.png|gif and preview/hero-walk.html (one self-contained file)."""
import base64, io, json, os, sys
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hero, mobs, ground
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'))
P = lambda *a: os.path.join(ROOT, *a)
PROPS = ['bush', 'bush_blue', 'bush_pink', 'sapling', 'signpost', 'tree_pink']
def small(im, n=128):
    """Few flat colours per picture: crisp pixels, small file."""
    a = im.convert('RGBA').split()[3].point(lambda v: 255 if v > 127 else 0)
    q = im.convert('RGB').quantize(n, dither=Image.Dither.NONE).convert('RGBA'); q.putalpha(a); return q
def main():
    for d in ('game/assets/props', 'docs/img', 'preview'): os.makedirs(P(d), exist_ok=True)
    art = {'hero': hero.sheet(), 'mobs': mobs.sheet(), 'ground': ground.build()}
    for p in PROPS: art[p] = small(Image.open(P('art/ref/props', p + '.png')), 48)
    art['rock_a'], art['rock_b'] = mobs.rock(True), mobs.rock(False)
    uri = {}
    for k, im in art.items():
        f = P('game/assets', ('props/' if k not in ('hero', 'mobs', 'ground') else '') + k + '.png'); im.save(f, optimize=True)
        uri[k] = 'data:image/png;base64,' + base64.b64encode(open(f, 'rb').read()).decode()
    t = open(P('art/tools/preview.template.html'), encoding='utf-8').read()
    open(P('preview/hero-walk.html'), 'w', encoding='utf-8').write(t.replace('/*ART*/{}', json.dumps(uri)))
    # stills for the docs, x4
    s = Image.new('RGBA', (64 * 8, 128), (134, 176, 92, 255)); s.alpha_composite(art['hero'].crop((0, 0, 512, 128)))
    s.resize((2048, 512), 0).convert('RGB').save(P('docs/img/hero-walk-sheet.png'), optimize=True)
    m = Image.new('RGBA', (48 * 8, 144), (134, 176, 92, 255))
    for r in range(3):
        for i, k in enumerate((0, 3, 4, 9, 10, 12, 13, 15)): m.alpha_composite(art['mobs'].crop((k * 48, r * 48, k * 48 + 48, r * 48 + 48)), (i * 48, r * 48))
    m.resize((1536, 576), 0).convert('RGB').save(P('docs/img/mobs.png'), optimize=True)
if __name__ == '__main__': main()
