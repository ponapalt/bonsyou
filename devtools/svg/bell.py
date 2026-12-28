"""いつもの梵鐘（1100。ほかの和鐘の素にもなる）と、撞木（surface10 と 1001〜1015）。"""
import math

from pen import blur, brush, d, group, linear, n, path, poly, radial, spline, svg, text

# ---- 梵鐘 ----------------------------------------------------------------
SIZE = (200, 300)
CX = 101
INK = '#0e1f1c'
# 高さ v ごとの半径（横から見た輪郭）
PROFILE = [(56, 55), (62, 61), (70, 65.5), (84, 69), (110, 73), (150, 76.5), (200, 79), (250, 82), (264, 84.5),
           (270, 87), (281, 87.5)]
BAND = (-42, 48)          # 正面から見える縦帯の角度（度）。左の帯に撞座がある


def radius(v):
    for (a, r), (b, s) in zip(PROFILE, PROFILE[1:]):
        if v <= b:
            return r + (s - r) * max(v - a, 0) / (b - a)
    return PROFILE[-1][1]


def at(deg, v):
    """胴の表面の点（角度、高さ）を画布の座標にする。目の高さは v=175 で、上の輪は上へ、下の輪は下へふくらむ。"""
    t = math.radians(deg)
    return CX + radius(v) * math.sin(t), v + (v - 175) * 0.075 * math.cos(t)


def ring(v, a=-90, b=90):
    k = max(2, int(abs(b - a) / 3))
    return [at(a + (b - a) * i / k, v) for i in range(k + 1)]


def patch(a, b, v0, v1):
    side = [at(b, v0 + (v1 - v0) * i / 8) for i in range(1, 8)]
    back = [at(a, v1 + (v0 - v1) * i / 8) for i in range(1, 8)]
    return poly(ring(v0, a, b) + side + ring(v1, b, a) + back)


def ridge(pts, w=1.1, close=False):
    """鋳物の盛り上がった筋。影の線の左上に、光の線を添える。"""
    return [path(poly(pts, close), stroke='#0b1c19', w=w + .5, opacity=.62),
            path(poly([(x - .5, y - .9) for x, y in pts], close), stroke='#c9e6cf', w=w * .75, opacity=.62)]


def dragon():
    """龍頭（りゅうず）。背中合わせの二頭の龍と、火焔宝珠。"""
    out = []
    arch = 'M84 47C82 33 90 25 101 25C112 25 120 33 118 47'
    out += [path(arch, stroke=INK, w=12), path(arch, stroke='url(#dr)', w=8.6)]
    out += [path(arch, stroke='#bcd8bf', w=1.3, opacity=.55, transform='translate(-1.6 -1.8)')]
    for a in range(-60, 61, 24):                        # うろこの節
        t = math.radians(a)
        x, y = 101 + 17 * math.sin(t), 42 - 17 * math.cos(t)
        out.append(path(f'M{n(x - 3.4 * math.sin(t))} {n(y + 3.4 * math.cos(t))}'
                        f'L{n(x + 3.4 * math.sin(t))} {n(y - 3.4 * math.cos(t))}', stroke=INK, w=.8, opacity=.6))
    head = ('M88 34C84 29 77 29 73 33L68 34C64 35 62 39 64 42L69 42.5L65 46C67 50 73 51 77 49'
            'L84 52C90 50 92 41 88 34Z')
    one = [path('M84 33C82 26 77 23 71 23C75 26 77 29 78 33Z', 'url(#dr)', INK, 1.4),
           path('M88 34L93 29L92 36L96 36L92 41L94 45L88 46Z', 'url(#dr)', INK, 1.2),
           path(head, 'url(#dr)', INK, 1.7),
           path('M69 42.5L78 43', stroke=INK, w=1.3),
           path('M71 42.6l1 2.4l1.2-2.2M75 42.8l1 2.2l1.2-2', '#e4efd8'),
           path('M73 35.5C75 33.5 79 33.5 81 36', stroke=INK, w=1.4),
           '<circle cx="77.6" cy="37.4" r="1.7" fill="#f1dc8a" stroke="#0e1f1c" stroke-width=".7"/>',
           path('M74 32C77 30.4 82 31 85 34', stroke='#d2ead0', w=.9, opacity=.7)]
    out += one + [group(one, transform=f'translate({2 * CX} 0) scale(-1 1)')]
    out += [path('M101 5C104 9 110 12 109 19C108 25 94 25 93 19C92 14 97 12 101 5Z', 'url(#dr)', INK, 1.6),
            '<circle cx="101" cy="18" r="4" fill="url(#gem)" stroke="#0e1f1c" stroke-width=".9"/>']
    return out


def lotus(deg, v):
    """撞座（つきざ）。胴の丸みに沿わせた八弁の蓮華。"""
    r = radius(v)

    def on(x, y):
        return at(deg + math.degrees(x / r), v + y)

    def circle(q, w=None, fill='none', **k):
        return path(poly([on(q * math.cos(t), q * math.sin(t)) for t in (i * math.pi / 24 for i in range(48))]),
                    fill, INK if w else None, w or 1, **k)
    out = [circle(16.5, 1.6, '#365a4e'), circle(14.8, .6, '#587f6c')]
    for off, q, f in ((22.5, 13.6, '#6d9680'), (0, 13, '#9cc3a4')):
        for i in range(8):
            t = math.radians(off + 45 * i)
            pts = []
            for u, s in ((.38, .13), (.62, .30), (.82, .27), (1, 0), (.82, -.27), (.62, -.30), (.38, -.13)):
                pts.append((q * u * math.cos(t) - q * s * math.sin(t), q * u * math.sin(t) + q * s * math.cos(t)))
            out.append(path(poly([on(*p) for p in spline(pts, 4)]), f, INK, .7))
    out.append(circle(4.8, .9, '#c4dcae'))
    for i in range(7):
        x, y = (0, 0) if i == 6 else (2.7 * math.cos(i * math.pi / 3), 2.7 * math.sin(i * math.pi / 3))
        px, py = on(x, y)
        out.append(f'<circle cx="{n(px)}" cy="{n(py)}" r=".75" fill="#24443b"/>')
    return out


def karakusa(v, h, a=-88, b=88, step=11):
    """帯の唐草。波の茎と、交互に巻くつる。"""
    stem = [at(a + (b - a) * i / 160, v + h * .3 * math.sin(math.radians((b - a) * i / 160 / step * 180)))
            for i in range(161)]
    out = [stem]
    for k in range(int((b - a) / step)):
        c, s = a + step * (k + .5), -1 if k % 2 else 1
        out.append([at(c + step * .30 * u * math.cos(4.4 * u * math.pi / 2), v - s * h * .12 + s * -h * .26 * u
                       * math.sin(4.4 * u * math.pi / 2)) for u in (j / 14 for j in range(3, 15))])
    return out


def verse():
    """涅槃経の無常偈を、右の行から彫る。"""
    out, mid, r = [], sum(BAND) / 2, radius(158)
    for col, line in enumerate(('諸行無常', '是生滅法', '生滅滅已', '寂滅為楽')):
        for row, ch in enumerate(line):
            x, y = 20.5 - col * 14 - 5, 139.5 + row * 10
            g = text(ch, 'serif', 700, (x, y, 9.8, 8.4), warp=lambda px, py: at(mid + math.degrees(px / r), py))
            out += [path(d([[(px + .5, py + .7) for px, py in c] for c in g]), '#d3ecd2', opacity=.55),
                    path(d(g), '#0b1f1b', opacity=.88)]
    return out


def bell(inscription=verse):
    """和鐘。(defs, 絵の部品) を返す。inscription は、池の間などに彫るものを返す関数。"""
    left = [(CX - radius(v), v) for v in range(56, 282)]
    right = [(2 * CX - x, y) for x, y in left[::-1]]
    top = spline([at(-90, 56), (55, 46), (76, 41.5), (101, 40), (126, 41.5), (147, 46), at(90, 56)])
    outline = poly(top + right[::-1] + ring(281)[::-1] + left[::-1])
    defs = [
        linear('body', 12, 0, 190, 0, [(0, '#1d3833'), (.10, '#3a6055'), (.30, '#8db89c'), (.42, '#7ba78f'),
                                       (.66, '#45705f'), (.88, '#23433b'), (.96, '#2f574d'), (1, '#4b7a6c')]),
        linear('down', 0, 45, 0, 285, [(0, '#d9efc4', .26), (.35, '#6fa58d', 0), (.7, '#0d2a2c', .22),
                                       (1, '#07181c', .52)]),
        linear('dr', 0, 5, 0, 52, [(0, '#a9cdaa'), (.5, '#5f8c76'), (1, '#2a4d43')]),
        radial('gem', 99.5, 16, 6, [(0, '#fff6c8'), (.5, '#e2b84e'), (1, '#8a5a1c')]),
        radial('nub', 0, 0, 1, [(0, '#dff2d6'), (.5, '#6f9c84'), (1, '#1f3d35')])
        .replace('userSpaceOnUse" cx="0" cy="0" r="1"', 'objectBoundingBox" cx=".36" cy=".3" r=".75"'),
        blur('b2', 2), blur('b5', 5),
        f'<clipPath id="c"><path d="{outline}"/></clipPath>',
        # 緑青と、鋳肌のざらつき
        '<filter id="rust" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" '
        'baseFrequency=".022 .035" numOctaves="4" seed="108"/><feColorMatrix values="0 0 0 0 .62  0 0 0 0 .86  '
        '0 0 0 0 .74  2.6 0 0 0 -1.25"/></filter>',
        '<filter id="grain" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" '
        'baseFrequency=".55" numOctaves="2" seed="8"/><feColorMatrix values="0 0 0 0 .03  0 0 0 0 .1  0 0 0 0 .09  '
        '0 1.6 0 0 -.72"/></filter>',
    ]
    b = [path(outline, 'url(#body)'), '<rect width="200" height="300" fill="url(#down)"/>',
         '<rect width="200" height="300" filter="url(#rust)" opacity=".38"/>',
         '<rect width="200" height="300" filter="url(#grain)" opacity=".42"/>']
    # 笠形と肩
    b += ridge(ring(59), 1.4)
    b += ridge([(101 + 38 * math.sin(t), 48.5 - 3.6 * math.cos(t)) for t in (math.radians(i) for i in range(-90, 91, 6))])
    # 上帯、中帯、下帯
    for v0, v1 in ((62, 77), (189, 206), (247, 265)):
        b.append(path(patch(-90, 90, v0, v1), '#123029', opacity=.26))
    for v, w in ((62, 1), (77, 1.5), (80, .7), (186, .7), (189, 1.4), (206, 1.4), (209, .7), (244, .7), (247, 1.4),
                 (265, 1.8)):
        b += ridge(ring(v), w)
    for v, h in ((69.5, 13), (256, 15)):
        for p in karakusa(v, h):
            b += ridge(p, .75)
    # 区画。縦帯で四つに分かれ、正面に一つ、左右に一つずつ見える
    lo, hi = BAND
    cells = [(lo - 90 + 8, lo - 8), (lo + 8, hi - 8), (hi + 8, hi + 82)]
    for a, c in cells:
        a, c = max(a, -89), min(c, 89)
        for v0, v1 in ((83, 129), (133, 182), (213, 241)):
            for q in (0, 1.6):
                e = q * .9
                pts = ring(v0 + q, a + e, c - e) + [at(c - e, v0 + (v1 - v0) * i / 9) for i in range(1, 9)] \
                    + ring(v1 - q, c - e, a + e) + [at(a + e, v1 + (v0 - v1) * i / 9) for i in range(1, 9)]
                b += ridge(pts, .95 - q * .25, True)
    # 縦帯の中の筋
    for c in BAND:
        for o in (-5, 5):
            for v0, v1 in ((83, 186), (209, 244)):
                b += ridge([at(c + o, v0 + (v1 - v0) * i / 20) for i in range(21)], .7)
    b += inscription()
    # 陰影。左から当たる光と、右の縁の照り返し
    b += [path(poly([at(-30, v) for v in range(80, 268, 4)] + [at(-20, v) for v in range(266, 78, -4)]), '#effff0',
               opacity=.34, filter='url(#b5)'),
          path(patch(-34, -4, 214, 262), '#eafcff', opacity=.32, filter='url(#b5)'),
          path(poly([at(84, v) for v in range(70, 276, 4)], False), stroke='#a7dccb', w=3, opacity=.5,
               filter='url(#b2)')]
    # 乳（ち）。四つの区画に 25 ずつ、縦帯に 2 ずつで、一周 108
    mid = (lo + hi) / 2
    nubs = [(a, v) for m in (mid - 90, mid, mid + 90) for a in (m + 14.2 * i for i in range(-2, 3))
            for v in (89.5, 97.7, 106, 114.3, 122.5)] + [(c, v) for c in BAND for v in (95, 116)]
    for a, v in sorted(nubs, key=lambda q: -abs(q[0])):
        if abs(a) > 97:
            continue
        x, y = at(a, v)
        x += 2.6 * math.sin(math.radians(a))            # 胴から突き出した分
        rx = 3.1
        b += [f'<ellipse cx="{n(x + 1)}" cy="{n(y + 1.6)}" rx="{rx}" ry="3" fill="#081815" opacity=".5"/>',
              f'<circle cx="{n(x)}" cy="{n(y)}" r="{rx}" fill="url(#nub)" stroke="{INK}" stroke-width=".7"/>']
    # 駒の爪
    b += [path(patch(-90, 90, 268, 282), 'url(#body)', opacity=.55), *ridge(ring(270), 1.2),
          path(poly(ring(278.6), False), stroke='#d4f0da', w=1.1, opacity=.5)]
    b += lotus(BAND[0], 197.5)
    out = [path(outline, INK, INK, 4.2)] + dragon() + [group(b, clip_path='url(#c)')]
    # 横へ出た乳は輪郭の外にも描く
    side = [(a, v) for a, v in nubs if 72 < abs(a) < 97]
    out.insert(1, group([f'<circle cx="{n(at(a, v)[0] + math.copysign(1.6, a))}" cy="{n(at(a, v)[1])}" r="3.1" '
                         f'fill="#54806d" stroke="{INK}" stroke-width="1.6"/>' for a, v in side]))
    return defs, out


# ---- 撞木 ----------------------------------------------------------------
LOG_SIZE = (260, 300)
TIE = (74, 194)           # 吊り縄が付くところ
SWING = {10: 0, 1001: -6, 1002: -12, 1003: -17, 1004: -21, 1005: -23, 1011: 3, 1012: 6, 1013: 9, 1014: 12, 1015: 14}


def rope(pts, w, cid):
    """縒った縄。帯を描いて、その中に斜めの縒り目を並べる。"""
    c = spline(pts, 12)
    line = poly(c, False)
    out = [path(line, stroke='#3a2614', w=w + 2.4), path(line, stroke='#d9bd86', w=w),
           path(line, stroke='#f6e6bd', w=w * .3, opacity=.8, transform=f'translate({n(-w * .18)} 0)')]
    acc, last = 0, c[0]
    for p in c[1:]:
        seg = math.dist(p, last)
        k = max(1, int(seg / .5))
        for i in range(k):
            acc += seg / k
            if acc >= 4:
                acc -= 4
                x, y = last[0] + (p[0] - last[0]) * i / k, last[1] + (p[1] - last[1]) * i / k
                t = math.atan2(p[1] - last[1], p[0] - last[0])
                u, v = math.cos(t), math.sin(t)
                h = w * .46
                out.append(path(f'M{n(x - v * h - u * 1.5)} {n(y + u * h - v * 1.5)}Q{n(x - v * h * .2 + u * 1.4)} '
                                f'{n(y + u * h * .2 + v * 1.4)} {n(x + v * h + u * 1.5)} {n(y - u * h + v * 1.5)}',
                                stroke='#7c5a2e', w=1, opacity=.9))
        last = p
    return out


def shumoku(dx):
    """撞木。dx は横へ振れた量。縄の上の端は動かず、丸太は水平のまま弧を描く。"""
    length = 176
    dy = -(length - math.sqrt(length * length - dx * dx))
    x0, x1, y0, y1 = 28, 239, 189, 224
    defs = [
        linear('wood', 0, y0, 0, y1, [(0, '#c98f4e'), (.18, '#f3cf90'), (.42, '#dda762'), (.75, '#a9692f'),
                                      (1, '#6d3d18')]),
        linear('tip', x1 - 34, 0, x1, 0, [(0, '#4b2710', 0), (1, '#4b2710', .55)]),
        linear('butt', x0, 0, x0 + 20, 0, [(0, '#4b2710', .5), (1, '#4b2710', 0)]),
        linear('fade', 0, 8, 0, 40, [(0, '#000'), (1, '#fff')]),
        '<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="260" height="300">'
        '<rect width="260" height="300" fill="url(#fade)"/></mask>',
        blur('b1', 1.2)]
    log = (f'M{x0 + 5} {y0}H{x1 - 8}C{x1 - 1} {y0 + 1} {x1} {y0 + 10} {x1} {(y0 + y1) / 2}'
           f'C{x1} {y1 - 10} {x1 - 1} {y1 - 1} {x1 - 8} {y1}H{x0 + 5}C{x0 - 1} {y1 - 4} {x0 - 1} {y0 + 4} {x0 + 5} {y0}Z')
    defs.append(f'<clipPath id="c"><path d="{log}"/></clipPath>')
    wood = [path(log, 'url(#wood)')]
    # 木目と節
    for i, y in enumerate((194, 199, 203.5, 208, 213, 217.5, 221)):
        pts = []
        for x in range(x0 - 4, x1 + 5, 8):
            q = y + 1.1 * math.sin(x * .031 + i * 1.7) + .5 * math.sin(x * .083 + i)
            for kx, ky in ((126, 208), (217, 201)):
                e = math.exp(-((x - kx) / 13) ** 2)
                q += e * (5.2 if y > ky else -5.2) * math.exp(-abs(y - ky) / 9)
            pts.append((x, q))
        wood.append(path(poly(spline(pts, 4), False), stroke='#7d4a1f', w=.9 if i % 2 else 1.3, opacity=.5))
    for kx, ky in ((126, 208), (217, 201)):
        wood += [f'<ellipse cx="{kx}" cy="{ky}" rx="6.5" ry="3.6" fill="#8a5222" stroke="#5a3010" stroke-width=".8"/>',
                 f'<ellipse cx="{kx}" cy="{ky}" rx="3" ry="1.6" fill="#542c0e"/>']
    wood += [path(f'M{x0} 195H{x1}', stroke='#fff3cf', w=2.6, opacity=.6, filter='url(#b1)'),
             f'<rect x="{x0 - 2}" y="{y0}" width="24" height="{y1 - y0}" fill="url(#butt)"/>',
             f'<rect x="{x1 - 34}" y="{y0}" width="36" height="{y1 - y0}" fill="url(#tip)"/>']
    # 撞く側の先の、ささくれ
    for y, w in ((193, 7), (197.5, 12), (202, 8), (206.5, 13), (211, 9), (215.5, 12), (220, 6)):
        wood.append(path(f'M{x1 + 1} {y}h{-w}', stroke='#432109', w=1, opacity=.75))
    body = [path(log, stroke='#2b1609', w=4), group(wood, clip_path='url(#c)')]
    # 丸太に巻いた縄
    wraps = []
    for t in TIE:
        for i in (-1.5, -.5, .5, 1.5):
            x = t + i * 5.6
            wraps += rope([(x - .6, y0 - 1.5), (x + 1.4, y0 + 9), (x + 1.6, y1 - 9), (x - .6, y1 + 1.5)], 4.6, '')
        wraps += rope([(t - 7, y0 - 3), (t, y0 - 6), (t + 7, y0 - 3)], 5.4, '')
    # 引き綱。先の房は、振れに遅れてついてくる
    px = 134
    lag = -dx * .75
    pull = rope([(px, y1 + 1), (px + lag * .2, y1 + 18), (px + lag * .62, y1 + 36), (px + lag, y1 + 50)], 5, '')
    ex, ey = px + lag, y1 + 50
    tilt = -math.degrees(math.atan2(lag * .4, 14))
    tassel = [path('M-4 3C-7 10 -7 16 -8 21L-5 19.5L-3 22L0 19.8L3 22L5 19.5L8 21C7 16 7 10 4 3Z', '#c8322b', '#3b0d0b', 1.5),
              path('M-2.5 6L-4 17M0 6V17M2.5 6L4 17', stroke='#7d1614', w=.9),
              path('M-4.5 -2H4.5V4H-4.5Z', '#e9bd52', '#3b2208', 1.3)]
    loop = rope([(px - 2.8, y0 - 1), (px - 1.6, y0 + 10), (px - 1.4, y1 - 10), (px - 2.8, y1 + 1)], 4.6, '') + \
        rope([(px + 2.8, y0 - 1), (px + 4, y0 + 10), (px + 4.2, y1 - 10), (px + 2.8, y1 + 1)], 4.6, '')
    hang = []
    for t in TIE:
        hang += rope([(t + 2, 9), (t + 2 + (dx - 2) * .5, 9 + (y0 - 14 + dy) * .5), (t + dx, y0 - 5 + dy)], 6.4, '')
    move = f'translate({n(dx)} {n(dy)})'
    return svg(LOG_SIZE, defs, [
        group(hang, mask='url(#m)'),
        group(pull + [group(tassel, transform=f'translate({n(ex)} {n(ey)}) rotate({n(tilt)})')] + body + wraps + loop,
              transform=move)])
