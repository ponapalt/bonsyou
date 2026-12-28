"""紹介ページ（site/）の図を作る。シェルと同じ SVG を 3 倍で描き、鐘と撞木を並べる。

使い方: python devtools/svg/site.py
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import bells
import effects
import rams
from pen import linear, path, radial, render, svg

IMG = Path(__file__).resolve().parents[2] / 'site/img'
K = 3
# 図の名前: (鐘, 撞木, 縄のコマ, [(エフェクト, 高さ)])
SCENES = {
    'wait': (1100, 0, 1000, []),
    'wait2': (1100, 1, 1000, []),                       # 目を離すと、こちらに替わる
    'strike': (1100, 0, 1015, [(2001, 20)]),
    'swap': (1104, 1, 1005, []),
    'load': (1100, 0, 1000, [(2091, 110), (2092, 110)]),
}


def belfry():
    """雪の夜の鐘楼。鐘と撞木の図（460x300）を、(90, 104) に重ねる。"""
    w, h = 640, 460
    defs = [radial('lamp', 330, 250, 300, [(0, '#e9b872', .42), (.45, '#a86f3c', .16), (1, '#a86f3c', 0)]),
            linear('snow', 0, 404, 0, 460, [(0, '#b9c6d8'), (1, '#5d6b83', 0)]),
            linear('side', 0, 0, 640, 0, [(0, '#000'), (.16, '#fff'), (.84, '#fff'), (1, '#000')]),
            '<mask id="m"><rect width="640" height="460" fill="url(#side)"/></mask>',
            linear('post', 0, 90, 0, 420, [(0, '#0a0d14'), (1, '#1b202b')])]
    roof = 'M320 8C300 34 180 50 8 78L22 92C120 84 220 82 320 82C420 82 520 84 618 92L632 78C460 50 340 34 320 8Z'
    cap = 'M320 6C300 32 180 48 8 76C120 66 240 58 320 40C400 58 520 66 632 76C460 48 340 32 320 6Z'
    return svg((w, h), defs, [
        f'<rect width="{w}" height="{h}" fill="url(#lamp)"/>',
        path('M0 418C120 400 220 408 320 404C430 400 540 402 640 416V460H0Z', 'url(#snow)', mask='url(#m)'),
        path('M70 414L78 392H562L570 414Z', '#1c212c'), path('M70 393C200 386 440 386 570 393L566 398H74Z', '#93a2b8'),
        path('M66 86H86L80 402H56ZM554 86H574L584 402H560Z', 'url(#post)'),
        path('M40 84H600V108H40Z', '#0b0e15'), path('M40 108H600', stroke='#6b4c2e', w=1.2, opacity=.7),
        path(roof, '#0b0e15'), path(cap, '#a9b7cb')]), (w, h)


if __name__ == '__main__':
    from PIL import Image
    tmp = IMG / 'tmp'
    tmp.mkdir(parents=True, exist_ok=True)
    big = {}

    def add(name, s, size):
        """SVG を K 倍の大きさで描くように、枠だけ書き換える。"""
        w, h = size
        big[name] = (s.replace(f'width="{w}" height="{h}" viewBox', f'width="{w * K}" height="{h * K}" viewBox', 1),
                     (w * K, h * K), tmp / f'{name}.png')
    for b, r, s, fx in SCENES.values():
        add(f'b{b}', bells.BELLS[b][1](), (200, 300))
        add(f'r{r}', rams.draw(r), rams.VIEW[2:])
        add(f's{s}', rams.ropes(rams.SWING[s]), rams.SIZE)
        for i, _ in fx:
            add(f'e{i}', *effects.draw(i))
    render(big.values())

    def load(name):
        return Image.open(tmp / f'{name}.png').convert('RGBA')
    out = {}
    for name, (b, r, s, fx) in SCENES.items():
        im = Image.new('RGBA', (460 * K, 300 * K))
        im.alpha_composite(load(f'b{b}'), (230 * K, 0))
        for i, y in fx:
            im.alpha_composite(load(f'e{i}'), (230 * K, y * K))
        dx = rams.SWING[s]
        im.alpha_composite(load(f's{s}'))
        im.alpha_composite(load(f'r{r}'), ((rams.VIEW[0] + dx) * K, (rams.VIEW[1] - rams.lift(dx)) * K))
        im.save(IMG / f'{name}.webp', quality=88, method=6)
        out[name] = im
    s, size = belfry()
    (IMG / 'belfry.svg').write_text(s, encoding='utf-8', newline='\n')
    render([(s, size, tmp / 'belfry.png')])
    # 共有されたときの画像。雪の夜に、鐘楼だけ
    import random
    from PIL import ImageDraw
    rnd = random.Random(108)
    og = Image.new('RGBA', (1200, 630), '#0b101c')
    scene = Image.open(tmp / 'belfry.png').convert('RGBA').resize((877, 630), Image.LANCZOS)
    scene.alpha_composite(out['wait'].resize((630, 411), Image.LANCZOS), (123, 142))
    og.alpha_composite(scene, (161, 0))
    snow = Image.new('RGBA', (2400, 1260))
    dr = ImageDraw.Draw(snow)
    for _ in range(170):
        x, y, q = rnd.uniform(0, 2400), rnd.uniform(0, 1260), rnd.uniform(1.5, 6)
        dr.ellipse((x - q, y - q, x + q, y + q), fill=(235, 241, 250, rnd.randint(70, 210)))
    og.alpha_composite(snow.resize((1200, 630), Image.LANCZOS))
    og.convert('RGB').save(IMG / 'ogp.png', optimize=True)
    icon = Image.new('RGBA', (900, 900))
    icon.alpha_composite(load('b1100'), (150, 0))
    icon.resize((64, 64), Image.LANCZOS).save(IMG / 'favicon.png', optimize=True)
    for f in tmp.iterdir():
        f.unlink()
    tmp.rmdir()
