"""各地の鐘（1100〜1108）。着せ替え「鐘」のパーツで、透明な surface0 に重ねる。"""
import math
import random
import re
from contextlib import contextmanager

import bell
from bell import CX, INK, SIZE, at, karakusa, lotus, patch, radius, ridge, ring
from pen import blur, brush, d, group, linear, n, path, poly, radial, spline, svg, text


@contextmanager
def profile(p):
    """at() や ring() が使う胴の輪郭を、一時的に差し替える。"""
    old, bell.PROFILE = bell.PROFILE, p
    try:
        yield
    finally:
        bell.PROFILE = old


def tone(s, ramp):
    """色を、明るさに合わせて ramp（暗い色から明るい色へ）の色に置き換える。"""
    cols = [tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in ramp]

    def f(m):
        c = m.group(0)
        v = (int(c[1:3], 16) * .3 + int(c[3:5], 16) * .59 + int(c[5:7], 16) * .11) / 255 * (len(cols) - 1)
        k = min(int(v), len(cols) - 2)
        return '#' + ''.join(f'{round(a + (b - a) * (v - k)):02x}' for a, b in zip(cols[k], cols[k + 1]))
    return re.sub(r'#[0-9a-f]{6}\b', f, s)


def wa(inscription, ramp=None, rust='.62 .86 .74', extra=(), under=(), defs=()):
    """和鐘の色と銘を変えたもの。under は鐘の後ろ、extra は鐘の前に描く。"""
    ds, body = bell.bell(inscription)
    ds, body = ''.join(ds), '\n'.join(body)
    if ramp:
        ds, body = tone(ds, ramp), tone(body, ramp)
        a, b, c = rust.split()
        ds = ds.replace('0 0 0 0 .62  0 0 0 0 .86  0 0 0 0 .74', f'0 0 0 0 {a}  0 0 0 0 {b}  0 0 0 0 {c}')
    return svg(SIZE, [ds, *defs], [*under, body, *extra])


def engrave(s, x, y, w, h, name='serif', weight=900, fill='#0b1f1b', edge='#d3ecd2', mid=3):
    """胴に沿わせた文字。(x, y) は、角度 mid の線から測った左上。"""
    r = radius(y + h / 2)
    g = text(s, name, weight, (x, y, w, h), warp=lambda px, py: at(mid + math.degrees(px / r), py))
    return [path(d([[(px + .5, py + .7) for px, py in c] for c in g]), edge, opacity=.6), path(d(g), fill)]


def apsara(x, y, s, flip=1, light='#c9e6cf', dark='#0b1c19'):
    """天衣をなびかせて飛ぶ天人（飛天）の浮き彫り。右を向く。"""
    body = ['M1 -9C5 -8 6 -4 3 0C1 4 -1 6 -5 8C-12 11 -20 8 -29 1C-22 1 -17 0 -12 -2C-7 -4 -4 -8 1 -9Z',     # 体と裳
            'M2 -7C7 -6 9 -4 13 -7L14.6 -5.4C10 -1 6 -2 2 -3Z',                                             # 腕
            'M12 -8C11 -12 13 -14 15 -16C17 -14 19 -12 18 -8C16 -6 14 -6 12 -8Z',                            # 捧げる蓮華
            'M-1 -18C-1 -22 5 -23 5 -19Z']                                                                   # 髷
    veil = ['M4 -6C-6 -30 -24 -26 -20 -14C-17 -8 -28 -8 -34 -16', 'M-2 5C-10 18 -22 10 -36 12C-41 13 -42 9 -38 8',
            'M-14 1L-27 2M-9 5L-20 5']
    cloud = ['M-22 18C-18 13 -13 14 -12 18C-8 12 0 13 1 18C6 14 11 16 11 20H-24C-26 20 -25 18 -22 18Z']
    out = []
    for q, o, c, w in ((.9, .8, dark, 2.2), (0, 1, light, .5)):
        g = [path(b, c, c, w) for b in body] + [path(v, stroke=c, w=w + .9) for v in veil[:2]] + [path(b, 'none', c, w + .7) for b in cloud]
        g.append(f'<circle cx="2.6" cy="-14.4" r="4.1" fill="{c}" stroke="{c}" stroke-width="{w}"/>')
        out.append(group(g, transform=f'translate({q} {q})', opacity=o))
    out += [path(veil[2], stroke=dark, w=.9, opacity=.8), path('M-1.4 -15.6C1 -18.6 5 -18 6.4 -15.6', stroke=dark, w=1.2, opacity=.8)]
    return group(out, transform=f'translate({n(x)} {n(y)}) scale({n(s * flip)} {s})')


# ---- 和鐘 ------------------------------------------------------------------
def usual():
    return wa(bell.verse)


def hokoji():
    """方広寺。徳川方が問題にした二句だけ、目立たせる。"""
    def ins():
        out = []
        for col, s in ((0, '国家安康'), (1, '君臣豊楽')):
            for row, ch in enumerate(s):
                out += engrave(ch, 3 - col * 20, 134.5 + row * 11.8, 14.5, 11, fill='#fffbe6', edge='#10100c')
        for x in (-32, -27, 24, 29):                    # まわりを埋める、小さな銘文
            out += ridge([at(3 + math.degrees(x / radius(158)), v) for v in range(138, 179, 2)], .8)
        return out
    return wa(ins, ['#0a0d0c', '#2a332c', '#5d6a55', '#98a283', '#e6e8cc'], '.72 .74 .55')


def byodoin():
    """平等院。天人、鳳凰、唐草で、余白なく飾る。"""
    def ins():
        out = [apsara(91, 161, .92), apsara(121, 161, .92, -1)]
        # 草の間の鳳凰
        for flip, x in ((1, 80), (-1, 126)):
            bird = ['M-14 3C-8 -3 -2 -4 3 -1C8 2 12 -2 11 -8C10 -12 14 -14 17 -11L21 -10L16 -8C17 0 10 9 1 8C-6 8 -9 5 -14 3Z',
                    'M-2 -2C-8 -13 -17 -14 -22 -11C-17 -9 -14 -3 -8 2', 'M-14 3C-22 3 -24 9 -30 8M-12 5C-19 8 -20 13 -27 13']
            out.append(group([path(p, c if i == 0 else 'none', c, w, transform=f'translate({q} {q})', opacity=.9)
                              for q, c, w in ((.8, '#0b1c19', 2.4), (0, '#c9e6cf', 1.2)) for i, p in enumerate(bird)],
                             transform=f'translate({x} 230) scale({.8 * flip} .8)'))
        for p in karakusa(197.5, 14, -28, 88):
            out += ridge(p, .8)
        for c in bell.BAND:                             # 縦帯にも唐草
            for v0, v1 in ((134, 184), (211, 243)):
                out += ridge([at(c + 3.4 * math.sin(v * .42), v) for v in range(v0, v1)], .8)
        return out
    return wa(ins, ['#0b1512', '#234338', '#4f8068', '#9ac79a', '#eef6cf'], '.75 .9 .6')


def chionin():
    """知恩院。画布いっぱいの大きさと、六字名号。"""
    wide = [(56, 63), (62, 70), (70, 75), (84, 78), (110, 81), (150, 83), (200, 84), (250, 88), (264, 91), (270, 95), (281, 95.5)]

    def ins():
        out = []
        for row, ch in enumerate('南無阿弥陀仏'):
            out += engrave(ch, -9.5, 135 + row * 18, 19, 16, edge='#e8f0ea', fill='#050807')
        return out
    with profile(wide):
        s = wa(ins, ['#07090b', '#20272a', '#48524f', '#7c877c', '#d5dccb'], '.5 .6 .55')
    return s


def dojoji(beat=0):
    """道成寺。大蛇になった清姫が巻きつき、焼いている。beat は炎の揺れのコマ（0〜2）。"""
    rnd = random.Random(beat)

    def flame(x, y, s, flip=1):
        s, lean = s * rnd.uniform(.88, 1.12), rnd.uniform(-9, 9)
        return group([path('M0 0C-13 -6 -15 -20 -7 -31C-6 -24 -2 -23 -1 -28C-1 -38 5 -44 8 -52C9 -40 18 -34 16 -22C19 -24 19 -28 18 -31'
                           'C25 -20 22 -5 10 0Z', 'url(#fl)', '#7a1206', 1.6),
                      path('M2 -2C-5 -7 -4 -15 1 -21C3 -15 7 -19 8 -26C13 -17 14 -6 8 -2Z', '#fff3a0', opacity=.9)],
                     transform=f'translate({x} {y}) skewX({n(lean)}) scale({n(s * flip)} {n(s)})')

    def coil(a0, a1, v0, v1, w0, w1):
        k = 34
        pts = []
        for i in range(k + 1):
            t = i / k
            deg = a0 + (a1 - a0) * t
            x, y = at(deg, v0 + (v1 - v0) * t)
            pts.append((x + 5 * math.sin(math.radians(deg)), y, w0 + (w1 - w0) * t))
        return pts

    def snake(pts):
        p = brush(pts, 3)
        out = [path(p, '#050d10', '#050d10', 3.6), path(p, 'url(#sn)')]
        c = spline(pts, 5)
        for i in range(2, len(c) - 2, 4):              # 腹板とうろこ
            (x, y, w), (x1, y1, _) = c[i], c[i + 1]
            t = math.atan2(y1 - y, x1 - x)
            u, v = math.cos(t), math.sin(t)
            out.append(path(f'M{n(x - v * w * .1)} {n(y + u * w * .1)}L{n(x - v * w * .46 - u)} {n(y + u * w * .46 - v)}',
                            stroke='#ffb52e', w=2.8, opacity=.95))
            for o, z in ((-.12, 0), (-.32, 2.4)):
                a, b = x - v * w * o + u * z, y + u * w * o + v * z
                out.append(path(f'M{n(a - 1.7 * u - 1.5 * v)} {n(b - 1.7 * v + 1.5 * u)}L{n(a + 1 * u)} {n(b + 1 * v)}'
                                f'L{n(a - 1.7 * u + 1.5 * v)} {n(b - 1.7 * v - 1.5 * u)}', stroke='#7fd0b0', w=.9, opacity=.7))
        return out
    body = snake(coil(-92, 92, 262, 238, 11, 18)) + snake(coil(-92, 92, 208, 178, 20, 21)) + \
        snake(coil(-92, 40, 148, 128, 21, 20) + [(163, 108, 19), (164, 84, 18), (153, 66, 17), (138, 62, 16)])
    # 炎のたてがみ
    mane = [group([flame(0, 0, k)], transform=f'translate({x} {y}) rotate({a})') for x, y, a, k in
            ((166, 98, 62, .5), (166, 82, 48, .62), (160, 66, 30, .7), (148, 54, 10, .72), (134, 48, -8, .6))]
    # 吐く火
    w = rnd.uniform(-4, 4)
    breath = [path(f'M106 80C88 70 74 {n(70 + w)} 58 {n(76 - w)}C62 80 58 82 46 {n(80 + w)}C38 80 26 {n(86 - w)} 8 {n(82 + w)}'
                   f'C18 90 20 94 12 {n(102 + w)}C30 98 36 104 46 {n(112 - w)}C48 104 56 104 66 {n(108 + w)}C82 108 96 100 108 92Z',
                   'url(#br)', '#7a1206', 1.8),
              path(f'M106 83C90 78 78 {n(80 + w)} 66 84C56 86 46 {n(88 - w)} 34 {n(90 + w)}C50 94 60 96 70 97C84 98 96 94 107 89Z', '#fff6b4')]
    head = [path('M143 45C153 42 165 50 166 64C159 60 154 60 150 64Z', '#0b0710', '#0b0710', 2),
            path('M149 50C152 36 162 30 172 30C164 36 161 44 159 55ZM133 46C131 32 137 22 147 17C142 26 143 36 145 48Z',
                 '#f6e2a0', '#3a1408', 1.8),
            path('M112 86C122 92 134 92 142 84L154 78C152 92 138 103 124 101C115 100 108 97 105 93Z', 'url(#sn)', '#050d10', 2.4),  # 下あご
            path('M104 78C114 80 128 80 140 80L142 88C132 93 118 92 107 92Z', '#6a0a12', '#050d10', 1.4),                         # 口の中
            path('M92 74C94 65 104 61 112 54C121 46 136 43 146 50C157 58 158 72 150 82C143 84 138 78 130 79C118 81 106 84 95 81C92 79 91 77 92 74Z',
                 'url(#sn)', '#050d10', 2.4),
            path('M98 80L101 91L105 80.6ZM108 80.6L110.4 88L113 80ZM120 79.6L122 86L125 79ZM112 94L114.4 86.4L117.6 95ZM124 96L126 89L129 95Z',
                 '#fffbe6', '#050d10', 1),
            path('M112 62L133 67C131 75 118 74 112 62Z', '#fff04a', '#3a0d08', 1.6), path('M123 66.4V72', stroke='#c00f0f', w=2.4),
            path('M107 57L137 65', stroke='#050d10', w=3.6),
            path('M137 74C141 72 144 68 144 63M104 68C108 66 110 66 112 67', stroke='#7fd0b0', w=1.2, opacity=.8),
            '<circle cx="98.6" cy="71.6" r="1.4" fill="#050d10"/>']
    defs = [linear('fl', 0, -52, 0, 0, [(0, '#ff3a14'), (.6, '#ff9a1e'), (1, '#ffe04a')]), linear('br', 8, 0, 108, 0, [(0, '#ff3a14'), (.55, '#ff8a1e'), (1, '#ffe04a')]),
            '<linearGradient id="sn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3f9a86"/>'
            '<stop offset=".55" stop-color="#1d5552"/><stop offset="1" stop-color="#0d2a30"/></linearGradient>']
    under = [flame(18, 292, 1.15), flame(182, 292, 1.2, -1), flame(24, 250, .9), flame(180, 246, .85, -1)]
    front = [flame(x, 298, s, f) for x, s, f in ((16, .7, 1), (46, .95, -1), (72, .66, 1), (100, .9, 1), (134, .72, -1), (152, .95, 1), (186, .74, -1))]
    return wa(bell.verse, ['#1a0806', '#5a2014', '#a8492a', '#ef9a4e', '#fff0b8'], '1 .55 .2', body + mane + breath + head + front, under, defs)


# ---- 外国の鐘 ----------------------------------------------------------------
def foreign(prof, top, cols, rim=None):
    """胴の土台。(defs, 輪郭, 胴) を返す。profile() の中で呼ぶ。cols は (暗, 中, 明, 縁の線)。"""
    v0, v1 = prof[0][0], prof[-1][0]
    left = [(CX - radius(v), v) for v in range(v0, v1 + 1)]
    right = [(2 * CX - x, y) for x, y in left]
    line = poly(spline([left[0], *top, right[0]]) + right + (rim or ring(v1))[::-1] + left[::-1])
    dark, mid, light, ink = cols
    defs = [linear('body', 14, 0, 188, 0, [(0, dark), (.12, mid), (.32, light), (.45, mid), (.8, dark), (.94, dark), (1, mid)]),
            linear('down', 0, 40, 0, 285, [(0, '#fff', .16), (.4, '#fff', 0), (1, '#000', .36)]), blur('b5', 5),
            f'<clipPath id="c"><path d="{line}"/></clipPath>',
            '<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" '
            'baseFrequency=".5" numOctaves="2" seed="8"/><feColorMatrix values="0 0 0 0 .05  0 0 0 0 .04  0 0 0 0 .03  '
            '0 1.6 0 0 -.74"/></filter>']
    base = [path(line, 'url(#body)'), '<rect width="200" height="300" fill="url(#down)"/>',
            '<rect width="200" height="300" filter="url(#grain)" opacity=".4"/>',
            path(patch(-34, -12, v0 + 20, v1 - 14), '#fff', opacity=.3, filter='url(#b5)')]
    return defs, line, base


def relief(pts, ink, light, w=1.1, close=False):
    return [path(poly(pts, close), stroke=ink, w=w + .5, opacity=.7),
            path(poly([(x - .5, y - .9) for x, y in pts], close), stroke=light, w=w * .75, opacity=.75)]


def seongdeok():
    """聖徳大王神鐘。胴のふくらみ、一頭の龍と音筒、九つずつの乳、向き合う飛天、花形の口。"""
    p = [(58, 58), (64, 63), (90, 69), (130, 75), (180, 79), (215, 80.5), (250, 80), (278, 78.5)]
    ink, light, dark = '#14201c', '#d6e4c2', '#2c443b'
    with profile(p):
        def wave(v, k=5):
            return [(x, y + k * abs(math.sin(math.radians(4 * (a + 10))))) for a, (x, y) in
                    ((-90 + 180 * i / 120, at(-90 + 180 * i / 120, v)) for i in range(121))]
        defs, line, b = foreign(p, [(58, 49), (80, 45), (101, 44), (122, 45), (144, 49)], (dark, '#5f8270', '#a9c5a4', ink), wave(278))
        for v in (62, 77):
            b += relief(ring(v), ink, light, 1.2)
        for q in karakusa(69.5, 13):
            b += relief(q, ink, light, .8)
        b += relief(wave(256), ink, light, 1.2) + relief(wave(273, 4.6), ink, light, 1)
        for i in range(-10, 11):                        # 口の帯の蓮華
            x, y = at(i * 9, 267)
            y += 5 * abs(math.sin(math.radians(4 * (i * 9 + 10))))
            b.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="2.7" fill="#a9c5a4" stroke="{ink}" stroke-width=".9"/>')
        for m in (-42, 48):                             # 乳廓
            for e in (0, 4):
                b += relief(ring(80 + e, m - 26 + e, m + 26 - e) + ring(131 - e, m + 26 - e, m - 26 + e), ink, light, 1, True)
            for a in (-14, 0, 14):
                for v in (93, 106, 119):
                    x, y = at(m + a, v)
                    fl = [(x + 4.6 * (1 - .28 * abs(math.sin(4 * t))) * math.cos(t) * math.cos(math.radians(m + a)),
                           y + 4.6 * (1 - .28 * abs(math.sin(4 * t))) * math.sin(t)) for t in (k * math.pi / 24 for k in range(48))]
                    b += [path(poly(fl), '#a9c5a4', ink, .9), f'<circle cx="{n(x)}" cy="{n(y)}" r="1.4" fill="{ink}"/>']
        b += [apsara(87, 176, 1.15, 1, light, ink), apsara(127, 176, 1.15, -1, light, ink)]
        b += lotus(-46, 212)
    top = [path('M112 46V14C112 9 128 9 128 14V46Z', 'url(#body)', ink, 2.2)]                       # 音筒
    for y in (18, 25, 32, 39):
        top += [path(f'M112 {y}Q120 {y + 2.4} 128 {y}', stroke=ink, w=1.3), path(f'M113 {y - 1}Q120 {y + 1.2} 127 {y - 1}', stroke=light, w=.8)]
    top += [path('M116 42C112 24 96 14 86 22C78 28 80 38 76 44', stroke=ink, w=12.5), path('M116 42C112 24 96 14 86 22C78 28 80 38 76 44', stroke='#7fa189', w=8.6),
            path('M112 33C106 22 96 17 88 23', stroke=light, w=1.4, opacity=.8),
            path('M88 34C84 27 74 28 71 34L63 36C59 38 58 43 62 46L84 49C92 47 93 40 88 34Z', '#7fa189', ink, 1.8),
            path('M62 42L76 43', stroke=ink, w=1.4), path('M82 30L92 22L89 33Z', '#a9c5a4', ink, 1.3),
            f'<circle cx="77" cy="36.5" r="1.9" fill="#f1dc8a" stroke="{ink}" stroke-width=".9"/>']
    return svg(SIZE, defs, [path(line, ink, ink, 4.2), *top, group(b, clip_path='url(#c)')])


def liberty():
    """自由の鐘。木の吊り台と、有名なひび。"""
    p = [(62, 50), (70, 57), (84, 60), (120, 63), (160, 68), (200, 77), (235, 84), (262, 89), (276, 90)]
    ink, light, dark = '#1f130c', '#f0cf9a', '#4a3020'
    with profile(p):
        defs, line, b = foreign(p, [(60, 52), (82, 47), (101, 46), (120, 47), (142, 52)], (dark, '#8a6244', '#c99c6c', ink))
        for v, w in ((66, 1.2), (72, 1), (112, 1.1), (222, 1.1), (227, 1.4), (252, 1), (257, 1.4), (270, 1.2)):
            b += relief(ring(v), ink, light, w)
        for s, w, y, h in (('ALL THE LAND UNTO ALL', 128, 77, 7.4), ('PASS AND STOW', 86, 90, 7.6),
                           ('PHILADA', 48, 101, 6.6), ('MDCCLIII', 44, 121, 7)):
            if w:
                b += engrave(s, -w / 2, y, w, h, fill=ink, edge=light, mid=0, weight=700)
        # ひび。上は細く、下は広げて鋲で止めてある
        crack = [(126, 281), (123, 262), (127, 246), (122, 228), (125, 210), (120, 192), (123, 176)]
        b += [path(poly([(x - 2.8, y) for x, y in crack] + [(x + 2.4, y) for x, y in crack[::-1]]), '#0a0503', '#0a0503', 1.4),
              path(poly([(x + 3.6, y) for x, y in crack], False), stroke=light, w=1.1, opacity=.8),
              path('M123 176L119 160L123 147L118 132L121 118L117 98', stroke='#0a0503', w=1.5)]
        for x, y in ((125, 252), (123.5, 204)):
            b.append(f'<circle cx="{x}" cy="{y}" r="4.6" fill="#8a6244" stroke="{ink}" stroke-width="1.5"/>'
                     f'<path d="M{x - 2.4} {y}H{x + 2.4}" stroke="{ink}" stroke-width="1.2"/>')
    defs.append(linear('wood', 0, 8, 0, 40, [(0, '#b0764a'), (.4, '#7d4b2a'), (1, '#3f2212')]))
    yoke = [path('M22 25C26 13 50 8 101 7C152 8 176 13 180 25L176 37C150 32 128 33 122 41H80C74 33 52 32 26 37Z', 'url(#wood)', ink, 3),
            path('M30 25C60 16 142 16 172 25M34 31C60 25 80 26 90 32M168 31C142 25 122 26 112 32', stroke='#2c160a', w=1.1, opacity=.7),
            path('M9 24H24V31H9ZM178 24H193V31H178Z', '#5b5f66', ink, 2),
            path('M84 9V50M118 9V50', stroke=ink, w=7.6), path('M84 9V50M118 9V50', stroke='#777c85', w=4.4),
            path('M92 46V38H110V46', '#8a6244', ink, 2)]
    return svg(SIZE, defs, [path(line, ink, ink, 4.2), *yoke, group(b, clip_path='url(#c)')])


def tsar():
    """ツァーリ・コロコル。欠けたかけらを、台座の前に置く。"""
    p = [(62, 54), (72, 63), (90, 67), (130, 71), (170, 75), (205, 79), (240, 85), (264, 91), (278, 92)]
    ink, light, dark = '#14130f', '#e3d6a6', '#36382f'
    with profile(p):
        defs, line, b = foreign(p, [(60, 53), (76, 47), (101, 45), (126, 47), (142, 53)], (dark, '#6d705c', '#adac88', ink))
        for v, w in ((68, 1.2), (74, 1), (92, 1.3), (212, 1.2), (218, 1), (240, 1.2), (246, 1.4), (268, 1.4)):
            b += relief(ring(v), ink, light, w)
        for v, h in ((83, 13), (229, 17)):
            for q in karakusa(v, h, step=15):
                b += relief(q, ink, light, .9)
        # 皇帝と女帝の立ち姿
        for m in (-34, 24):
            r = radius(150)
            oval = [at(m + math.degrees(19 * math.cos(t) / r), 152 + 44 * math.sin(t)) for t in (k * math.pi / 30 for k in range(60))]
            b += relief(oval, ink, light, 1.6, True)
            x, y = at(m, 150)
            fig = 'M-4 -20L-5 -27L-2 -24L0 -29L2 -24L5 -27L4 -20C5 -14 3 -12 3 -11C9 -9 10 -2 9 4C12 14 13 26 14 34H-14C-13 26 -12 14 -9 4C-10 -2 -9 -9 -3 -11C-3 -12 -5 -14 -4 -20Z'
            c = f'translate({n(x)} {n(y)}) scale(.9 1)'
            b += [path(fig, ink, ink, 2, transform=c, opacity=.7), path(fig, '#c2bd95', transform=c),
                  path('M-3 -8L-6 33M3 -8L6 33M0 -8V33M9 2L15 -12M-9 2L-13 8', stroke=ink, w=1.1, transform=c),
                  f'<circle cx="{n(x + 13.4)}" cy="{n(y - 13)}" r="2.2" fill="#c2bd95" stroke="{ink}" stroke-width=".9"/>']
    chip = 'M124 292L128 262L122 244L134 226L141 206L153 214L164 230L172 256L176 292Z'
    piece = 'M132 288L137 262L133 246L145 232L152 214L164 221L176 238L185 264L192 288Z'
    b += [path(chip, '#070604', '#070604', 2), path('M124 292L128 262L122 244L134 226L141 206L153 214', stroke='#8f8c70', w=2.4)]
    front = [path('M4 280H196V297H4Z', 'url(#stone)', ink, 2.2), path('M5 288H195M40 280V288M84 288V297M120 280V288M160 288V297', stroke='#5e5a52', w=1.1),
             group([path(piece, 'url(#pc)', ink, 2.6), path('M137 262L133 246L145 232L152 214L164 221', stroke=light, w=1.5),
                    path('M137 268C155 262 170 262 186 268M134.5 276C154 270 172 270 188.6 276M146 236C156 232 166 234 174 238', stroke=ink, w=1.4)],
                   transform='translate(2 5)')]
    defs += [linear('stone', 0, 280, 0, 297, [(0, '#d9d2c4'), (1, '#8d867a')]), linear('pc', 130, 214, 190, 288, [(0, '#adac88'), (1, '#4a4c3f')]),
             radial('orb', 97, 30, 14, [(0, '#fff6c8'), (.5, '#e2b84e'), (1, '#8a5a1c')])]
    cross = 'M98.6 22V15H92.5V10.4H98.6V4H103.4V10.4H109.5V15H103.4V22Z'
    top = [path('M84 50C84 42 92 40 101 40C110 40 118 42 118 50Z', 'url(#body)', ink, 2), path(cross, 'url(#orb)', ink, 1.8),
           f'<circle cx="101" cy="32" r="10.5" fill="url(#orb)" stroke="{ink}" stroke-width="2"/>',
           path('M91 32H111M101 22V32', stroke='#7a4d12', w=1.6)]
    return svg(SIZE, defs, [*top, path(line, ink, ink, 4.2), group(b, clip_path='url(#c)'), *front])


# ---- もはや鐘ではない ------------------------------------------------------------
def manju():
    """釣鐘まんじゅう。一口かじってある。"""
    ink = '#4a2208'
    s = wa(lambda: engrave('鐘', -17, 139, 34, 38, fill='#5a2408', edge='#ffe2ae'),
           ['#5a2a0c', '#a35a1e', '#d9923e', '#f4c77a', '#fff0cc'], '1 .8 .45')
    # かじった跡のまるみ。後ろまで抜いて、断面のあんこを見せる
    bites = ((190, 66, 17), (170, 82, 15), (176, 105, 15), (190, 124, 13), (158, 62, 13), (186, 44, 18))
    hole = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in bites)
    big = ''.join(f'<circle cx="{x}" cy="{y}" r="{r + e}"/>' for e in (0,) for x, y, r in bites)
    rnd = random.Random(5)
    beans = ''.join(f'<ellipse cx="{n(rnd.uniform(134, 186))}" cy="{n(rnd.uniform(46, 138))}" rx="3" ry="2.2" fill="#6d2f2c" '
                    f'transform="rotate(0)"/>' for _ in range(90))
    ring_ = ''.join(f'<circle cx="{x - 3}" cy="{y + 2}" r="{r + 11}"/>' for x, y, r in bites)
    crust = ''.join(f'<circle cx="{x - 3}" cy="{y + 2}" r="{r + 15}"/>' for x, y, r in bites)
    i = s.index('</defs>')
    line = re.search(r'<clipPath id="c"><path d="([^"]+)"', s).group(1)
    defs = (f'<mask id="bite" maskUnits="userSpaceOnUse" x="0" y="0" width="200" height="300"><rect width="200" height="300" fill="#fff"/>'
            f'<g fill="#000">{hole}</g></mask><clipPath id="an">{ring_}</clipPath><clipPath id="cr">{crust}</clipPath>'
            f'<clipPath id="bd"><path d="{line}"/></clipPath>')
    head, body = s[:i] + defs + '</defs>', s[i + 7:].replace('</svg>', '')
    cut = (f'<g clip-path="url(#bd)"><g clip-path="url(#cr)"><rect width="200" height="300" fill="#fbe3ae"/></g>'
           f'<g clip-path="url(#an)"><rect width="200" height="300" fill="#3f1414"/>{beans}</g>'
           f'<g fill="none" stroke="{ink}" stroke-width="3.4">{big}</g></g>')
    crumbs = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#e0a050" stroke="{ink}" stroke-width=".9"/>'
                     for x, y, r in ((186, 150, 2.6), (194, 170, 1.8), (189, 186, 1.5)))
    pleat = ''.join(f'{"L" if k else "M"}{n(6 + k * 9.4)} {274 if k % 2 else 268}' for k in range(21))
    paper = path(pleat + 'L186 296H14Z', '#fffdf4', '#8a7a60', 2) + \
        ''.join(path(f'M{n(6 + k * 9.4)} {274 if k % 2 else 268}L{n(14 + k * 8.6)} 296', stroke='#cfc3a8', w=1.1) for k in range(1, 20))
    return f'{head}<g mask="url(#bite)">{body}{cut}</g>{crumbs}{paper}</svg>'


# 番号: (着せ替えの名前, 描く関数)。名前は、利用者の選んだ着せ替えとして SSP が覚えるので、あとから変えない
BELLS = {1100: ('いつもの鐘', usual), 1101: ('方広寺', hokoji), 1102: ('平等院', byodoin), 1103: ('知恩院', chionin),
         1104: ('道成寺', dojoji), 1105: ('聖徳大王神鐘', seongdeok), 1106: ('自由の鐘', liberty),
         1107: ('ツァーリ・コロコル', tsar), 1108: ('釣鐘まんじゅう', manju)}
