"""SVG を組み立てる道具と、Chrome で PNG にする道具。"""
import functools
import io
import math

FONTS = dict(sans='C:/Windows/Fonts/NotoSansJP-VF.ttf', serif='C:/Windows/Fonts/NotoSerifJP-VF.ttf')
CHARS = ''.join(sorted(set(     # 絵の中で使う文字。足りないと KeyError になる
    '涅槃状態梵鐘煩悩退散百八諸行無常是生滅法已寂為楽ホームランフルコンボ!%.… 0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    'exeは応答していません成仏させる来年まで待つを読み込んでいます電源切らないください実績解除しましたなのにひとりで'
    '年末失いましたあけましておめでとうフライング広告その、高く買います今すぐ無料査定国家安康君臣豊楽南阿弥陀仏送話教え入力宛先文謹賀新超サキティシュゥッ鐘中へ欲エゴ【】耳元さやく除夜振意味※ヤホ推奨ぉ〜左右るご')))


def n(v):
    return f'{v:.2f}'.rstrip('0').rstrip('.')


def poly(pts, close=True):
    """点の列を、折れ線の path の d にする。"""
    return 'M' + 'L'.join(f'{n(x)} {n(y)}' for x, y in pts) + ('Z' if close else '')


def path(d, fill='none', stroke=None, w=1, **kw):
    a = f'<path d="{d}" fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{n(w)}" stroke-linejoin="round" stroke-linecap="round"'
    for k, v in kw.items():
        a += f' {k.replace("_", "-")}="{v}"'
    return a + '/>'


def group(items, **kw):
    return '<g' + ''.join(f' {k.replace("_", "-")}="{v}"' for k, v in kw.items()) + '>' + '\n'.join(items) + '</g>'


def stops(cols):
    out = ''
    for c in cols:
        o, col = c[0], c[1]
        out += f'<stop offset="{o}" stop-color="{col}"' + (f' stop-opacity="{c[2]}"' if len(c) > 2 else '') + '/>'
    return out


def linear(i, x1, y1, x2, y2, cols):
    return (f'<linearGradient id="{i}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">'
            f'{stops(cols)}</linearGradient>')


def radial(i, x, y, r, cols):
    return f'<radialGradient id="{i}" gradientUnits="userSpaceOnUse" cx="{x}" cy="{y}" r="{r}">{stops(cols)}</radialGradient>'


def blur(i, s):
    return f'<filter id="{i}" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="{s}"/></filter>'


def svg(size, defs, body):
    w, h = size
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
            f'<defs>{"".join(defs)}</defs>\n' + '\n'.join(body) + '\n</svg>\n')


def spline(pts, step=10):
    """点（成分はいくつでもよい）を通るなめらかな曲線を、細かい点の列にする（Catmull-Rom）。"""
    p = [pts[0], *pts, pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for s in range(step):
            t = s / step
            out.append(tuple(0.5 * (2 * q + (r - o) * t + (2 * o - 5 * q + 4 * r - u) * t * t
                                    + (3 * q - o - 3 * r + u) * t ** 3) for o, q, r, u in zip(a, b, c, d)))
    return out + [tuple(pts[-1])]


def brush(pts, step=10):
    """(x, y, 太さ) の列を、太さの変わる筆の線（閉じた輪郭）にする。"""
    c = spline(pts, step)
    left, right = [], []
    for i, (x, y, w) in enumerate(c):
        x0, y0, _ = c[max(i - 1, 0)]
        x1, y1, _ = c[min(i + 1, len(c) - 1)]
        a = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
        dx, dy = math.cos(a) * w / 2, math.sin(a) * w / 2
        left.append((x + dx, y + dy))
        right.append((x - dx, y - dy))

    def cap(p, w, a):
        return [(p[0] + math.cos(a + t * math.pi / 8) * w / 2, p[1] + math.sin(a + t * math.pi / 8) * w / 2)
                for t in range(1, 8)]
    a1 = math.atan2(c[-1][1] - c[-2][1], c[-1][0] - c[-2][0]) - math.pi / 2
    a0 = math.atan2(c[1][1] - c[0][1], c[1][0] - c[0][0]) + math.pi / 2
    return poly(left + cap(c[-1], c[-1][2], a1)[::-1] + right[::-1] + cap(c[0], c[0][2], a0)[::-1])


@functools.lru_cache(None)
def _font(name, weight):
    from fontTools import subset
    from fontTools.ttLib import TTFont
    from fontTools.varLib import instancer
    f = TTFont(FONTS[name])
    s = subset.Subsetter(subset.Options(layout_features=[], hinting=False))
    s.populate(text=CHARS)
    s.subset(f)
    b = io.BytesIO()
    f.save(b)
    b.seek(0)
    return instancer.instantiateVariableFont(TTFont(b), dict(wght=weight))


@functools.lru_cache(None)
def glyph(ch, name, weight):
    """1 文字の輪郭（点の列の列。1em = 1、下向きが正、ベースラインが 0）と送り幅。"""
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    f = _font(name, weight)
    gs, em = f.getGlyphSet(), f['head'].unitsPerEm
    g = f.getBestCmap()[ord(ch)]
    pen = DecomposingRecordingPen(gs)
    gs[g].draw(pen)
    out, cur = [], []
    for op, a in pen.value:
        if op == 'moveTo':
            cur = [a[0]]
        elif op == 'lineTo':
            x, y = cur[-1]
            cur += [(x + (a[0][0] - x) * t / 8, y + (a[0][1] - y) * t / 8) for t in range(1, 9)]
        elif op == 'qCurveTo':
            q = list(a)
            on = [((q[i][0] + q[i + 1][0]) / 2, (q[i][1] + q[i + 1][1]) / 2) for i in range(len(q) - 2)] + [q[-1]]
            for c, e in zip(q[:-1], on):
                x, y = cur[-1]
                cur += [((1 - t) ** 2 * x + 2 * t * (1 - t) * c[0] + t * t * e[0],
                         (1 - t) ** 2 * y + 2 * t * (1 - t) * c[1] + t * t * e[1])
                        for t in (i / 6 for i in range(1, 7))]
        elif op in ('closePath', 'endPath'):
            x, y = cur[-1]
            a0 = cur[0]
            cur += [(x + (a0[0] - x) * t / 8, y + (a0[1] - y) * t / 8) for t in range(1, 8)]
            out.append([(px / em, -py / em) for px, py in cur])
        else:
            raise ValueError(op)
    return out, gs[g].width / em


def text(s, name='sans', weight=900, box=(0, 0, 100, 40), track=0.0, warp=None):
    """文字列の輪郭を、box（x, y, 幅, 高さ）にちょうど収めて、点の列の列にする。warp は (x, y) を動かす関数。"""
    cs, x = [], 0
    for ch in s:
        g, adv = glyph(ch, name, weight)
        cs += [[(px + x, py) for px, py in c] for c in g]
        x += adv + track
    xs, ys = [p[0] for c in cs for p in c], [p[1] for c in cs for p in c]
    x0, y0, sx, sy = min(xs), min(ys), box[2] / (max(xs) - min(xs)), box[3] / (max(ys) - min(ys))
    cs = [[(box[0] + (px - x0) * sx, box[1] + (py - y0) * sy) for px, py in c] for c in cs]
    return [[warp(*p) for p in c] for c in cs] if warp else cs


def d(contours):
    return ''.join(poly(c) for c in contours)


def render(jobs):
    """[(SVG の文字列, (幅, 高さ), 書き出す PNG)] を Chrome で描く。背景は透明。4 倍で描いて縮める。"""
    from PIL import Image
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        # GPU で描くと、同じ SVG でも起動のたびに画素が変わることがある
        b = p.chromium.launch(channel='chrome', args=['--disable-gpu'])
        g = b.new_page(device_scale_factor=4)
        for s, (w, h), png in jobs:
            g.set_viewport_size(dict(width=w, height=h))
            g.set_content('<style>*{margin:0}svg{display:block}</style>' + s)
            im = Image.open(io.BytesIO(g.screenshot(omit_background=True))).convert('RGBA')
            # 透明な画素の色が縁に混ざらないように、アルファを掛けてから縮める
            im.convert('RGBa').resize((w, h), Image.LANCZOS).convert('RGBA').save(png, optimize=True)
        b.close()
