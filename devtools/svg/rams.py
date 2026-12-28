"""撞木。縄（1000〜1015）と、撞くもの（着せ替え「撞木」）を別々に描き、surfaces.txt の element で組み合わせる。"""
import math
import random

from pen import blur, d, group, linear, n, path, poly, radial, spline, svg, text

SIZE = (260, 300)
TIE = (74, 194)           # 吊り縄が付くところ
PULL = 134                # 引き綱が付くところ
TOP, BOTTOM = 184, 226    # 吊り縄の下の端と、引き綱の上の端
# 縄の番号: 横へ振れた量
SWING = {1000: 0, 1001: -6, 1002: -12, 1003: -17, 1004: -21, 1005: -23, 1011: 3, 1012: 6, 1013: 9, 1014: 12, 1015: 14}
# 撞くものの画布。SIZE の中での左上と大きさ。いちばん左へ振れても、座標が負にならない
VIEW = (23, 150, 223, 110)
X0, X1 = 28, 239          # 撞くものの左右の端。右の端が鐘に当たる
MID = 206.5
INK = '#2b1609'


def lift(dx):
    """弧を描いて上がる量。"""
    return round(176 - math.sqrt(176 * 176 - dx * dx))


def rope(pts, w):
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


def ropes(dx):
    """吊り縄と引き綱。上の端は動かない。引き綱の房は、振れに遅れてついてくる。"""
    dy = -lift(dx)
    defs = [linear('fade', 0, 8, 0, 40, [(0, '#000'), (1, '#fff')]),
            '<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="260" height="300">'
            '<rect width="260" height="300" fill="url(#fade)"/></mask>']
    hang = []
    for t in TIE:
        hang += rope([(t + 2, 9), (t + 2 + (dx - 2) * .5, 9 + (TOP - 9 + dy) * .5), (t + dx, TOP + 2 + dy)], 6.4)
    lag, y = -dx * .75, BOTTOM - 1
    pull = rope([(PULL, y), (PULL + lag * .2, y + 17), (PULL + lag * .62, y + 35), (PULL + lag, y + 49)], 5)
    tilt = -math.degrees(math.atan2(lag * .4, 14))
    tassel = [path('M-4 3C-7 10 -7 16 -8 21L-5 19.5L-3 22L0 19.8L3 22L5 19.5L8 21C7 16 7 10 4 3Z', '#c8322b', '#3b0d0b', 1.5),
              path('M-2.5 6L-4 17M0 6V17M2.5 6L4 17', stroke='#7d1614', w=.9),
              path('M-4.5 -2H4.5V4H-4.5Z', '#e9bd52', '#3b2208', 1.3)]
    return svg(SIZE, defs, [group(hang, mask='url(#m)'), group(
        pull + [group(tassel, transform=f'translate({n(PULL + lag)} {n(y + 49)}) rotate({n(tilt)})')],
        transform=f'translate({n(dx)} {dy})')])


def tied(edges):
    """撞くものに巻いた縄。edges は、左、中、右の縄のところの (上端, 下端)。細いものには、縄を継ぎ足して届かせる。"""
    out = []
    for t, (a, b) in zip((TIE[0], TIE[1]), (edges[0], edges[2])):
        if a > TOP + 5:
            out += rope([(t, TOP), (t, a - 2)], 6.4)
        for i in (-1.5, -.5, .5, 1.5):
            x, q = t + i * 5.6, (b - a) / 4
            out += rope([(x - .6, a - 1.5), (x + 1.4, a + q), (x + 1.6, b - q), (x - .6, b + 1.5)], 4.6)
        out += rope([(t - 7, a - 3), (t, a - 6), (t + 7, a - 3)], 5.4)
    a, b = edges[1]
    for x in (PULL - 2.8, PULL + 2.8):
        q = (b - a) / 4
        out += rope([(x, a - 1), (x + 1.2, a + q), (x + 1.4, b - q), (x, b + 1)], 4.6)
    if b < BOTTOM - 3:
        out += rope([(PULL, b + 1), (PULL, BOTTOM + 1)], 5)
    return out


def clip(shape, items, ink=INK, w=4):
    """形の中だけに items を描き、外側に縁を付ける。(defs, 部品)"""
    return [f'<clipPath id="c"><path d="{shape}"/></clipPath>'], [path(shape, stroke=ink, w=w), group(items, clip_path='url(#c)')]


# ---- 撞くもの。どれも (defs, 部品, 縄を巻くところの上下の端) を返す ---------------------------------
def log():
    """いつもの撞木。"""
    x0, x1, y0, y1 = X0, X1, 189, 224
    defs = [
        linear('wood', 0, y0, 0, y1, [(0, '#c98f4e'), (.18, '#f3cf90'), (.42, '#dda762'), (.75, '#a9692f'), (1, '#6d3d18')]),
        linear('tip', x1 - 34, 0, x1, 0, [(0, '#4b2710', 0), (1, '#4b2710', .55)]),
        linear('butt', x0, 0, x0 + 20, 0, [(0, '#4b2710', .5), (1, '#4b2710', 0)]), blur('b1', 1.2)]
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
    return defs, [path(log, stroke='#2b1609', w=4), group(wood, clip_path='url(#c)')], ((189, 224),) * 3


def tuna():
    """冷凍マグロ。頭から行く。"""
    ink = '#0d1a2e'
    shape = 'M240 208C232 192 208 178 168 177C126 177 92 193 62 203L62 211C92 222 128 236 168 236C206 236 232 223 240 208Z'
    defs = [linear('bd', 0, 177, 0, 236, [(0, '#16294f'), (.3, '#2f5288'), (.46, '#7ea0c4'), (.56, '#e8f1f7'), (.85, '#c3d2de'), (1, '#8a9db2')]),
            linear('ye', 0, 160, 0, 250, [(0, '#ffe04a'), (1, '#e09a10')]), blur('b1', 1.4)]
    rnd = random.Random(3)
    frost = [f'<ellipse cx="{n(rnd.uniform(70, 235))}" cy="{n(rnd.uniform(178, 200))}" rx="{n(rnd.uniform(4, 13))}" ry="{n(rnd.uniform(1.5, 4))}" '
             f'fill="#fff" opacity="{n(rnd.uniform(.35, .75))}"/>' for _ in range(26)]
    c, b = clip(shape, [path(shape, 'url(#bd)'), group(frost, filter='url(#b1)'),
                        path('M206 184C198 196 198 216 207 229', stroke=ink, w=2), path('M206 184C214 194 215 216 207 229', stroke='#54749c', w=1.4),
                        path('M240 209C232 210 228 212 224 216', stroke=ink, w=1.8), path('M64 206C110 204 150 200 200 204', stroke='#54749c', w=1, opacity=.8)], ink)
    fins = [path('M66 207C52 200 42 184 28 170C32 188 42 200 45 207C42 214 32 226 29 244C44 230 54 214 66 207Z', '#1f3a68', ink, 2.4),
            path('M124 184C118 172 110 164 100 160C104 170 106 180 106 189Z', 'url(#ye)', ink, 2),
            path('M120 230C114 240 106 248 96 252C101 242 103 234 104 226Z', 'url(#ye)', ink, 2),
            path('M182 178C174 168 164 164 152 163C158 168 160 174 160 179Z', '#1f3a68', ink, 2)]
    fins += [path(f'M{x} {a}l-7 {-5 * s}l1 {6 * s}Z', 'url(#ye)', ink, 1.3) for x, a, s in
             ((100, 190, 1), (90, 194, 1), (82, 197, 1), (100, 225, -1), (90, 221, -1), (82, 218, -1))]
    eye = ['<circle cx="221" cy="201" r="5.4" fill="#f4f7f2" stroke="#0d1a2e" stroke-width="1.6"/><circle cx="222" cy="201.6" r="2.7" fill="#0d1a2e"/>',
           path('M198 212C188 210 176 212 166 220C178 222 190 220 198 216Z', '#24457a', ink, 1.6)]
    ice = [path(f'M{x} {y}V{y + h}', stroke='#d9f2ff', w=3.4) + path(f'M{x} {y}V{y + h}', stroke='#fff', w=1.2)
           for x, y, h in ((160, 236, 8), (170, 236, 13), (181, 235, 6))]
    spark = [path(f'M{x} {y - r}Q{x} {y} {x + r} {y}Q{x} {y} {x} {y + r}Q{x} {y} {x - r} {y}Q{x} {y} {x} {y - r}Z', '#fff')
             for x, y, r in ((214, 184, 6), (112, 197, 5), (152, 224, 5))]
    return defs + c, fins + ice + b + eye + spark, ((201, 213), (184, 230), (179, 234))


def shrimp():
    """年越しそばの海老天。"""
    ink = '#5a2a08'
    rnd = random.Random(31)
    pts = []
    for i in range(46):                                  # 衣のでこぼこ
        t = 2 * math.pi * i / 46
        ex, k = 88, rnd.uniform(.92, 1.08) if i % 2 else rnd.uniform(1.0, 1.14)
        x, y = 150 + ex * math.copysign(abs(math.cos(t)) ** .55, math.cos(t)), 207 + 19 * k * math.copysign(abs(math.sin(t)) ** .55, math.sin(t))
        pts.append((x, y))
    shape = poly(spline(pts + [pts[0]], 5))
    defs = [linear('ko', 0, 186, 0, 230, [(0, '#ffe9a0'), (.4, '#f5bf4e'), (.8, '#d98a22'), (1, '#a85c12')]),
            linear('tl', 28, 0, 70, 0, [(0, '#ff7a4a'), (1, '#c8281c')])]
    crumbs = []
    for _ in range(110):
        x, y, r = rnd.uniform(62, 238), rnd.uniform(187, 228), rnd.uniform(1.6, 4)
        crumbs.append(f'<circle cx="{n(x + .8)}" cy="{n(y + 1)}" r="{n(r)}" fill="#a85c12" opacity=".5"/>'
                      f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{rnd.choice(("#ffe08a", "#ffd062", "#f7c04a", "#fff0b8"))}"/>')
    c, b = clip(shape, [path(shape, 'url(#ko)'), *crumbs, path('M70 194C120 189 190 189 228 195', stroke='#fffbe0', w=2.6, opacity=.6)], ink)
    tail = [path(p, 'url(#tl)', '#5a0f0a', 2.2) for p in
            ('M70 204C58 192 44 180 29 178C30 190 42 204 66 209Z', 'M70 210C58 220 44 232 29 234C30 222 42 210 66 205Z', 'M72 202L52 207L72 212Z')]
    tail.append(path('M62 199C52 192 44 186 36 183M62 215C52 222 44 227 36 229', stroke='#ffb08a', w=1.4))
    return defs + c, tail + b, ((189, 225),) * 3


def bread():
    """フランスパン。焼いて三日目。"""
    ink = '#4a2208'
    shape = 'M30 207C32 194 50 188 74 187C120 184 170 184 206 188C226 190 238 198 239 207C238 217 226 225 206 226C170 229 120 229 74 226C50 225 32 219 30 207Z'
    defs = [linear('cr', 0, 185, 0, 229, [(0, '#e9ad5a'), (.35, '#cf8430'), (.75, '#a55a1a'), (1, '#6e360e')]), blur('b1', 1)]
    cuts = []
    for x in (52, 96, 154, 214):
        p = f'M{x - 16} 214C{x - 12} 202 {x + 2} 192 {x + 18} 191C{x + 14} 202 {x} 213 {x - 16} 214Z'
        cuts += [path(p, '#f7dfa8', '#8a4a14', 1.6), path(f'M{x - 11} 211C{x - 4} 204 {x + 4} 197 {x + 13} 194', stroke='#fff3d0', w=2),
                 path(f'M{x - 16} 214C{x - 12} 202 {x + 2} 192 {x + 18} 191', stroke='#6e360e', w=2.4)]
    rnd = random.Random(2)
    flour = [f'<circle cx="{n(rnd.uniform(36, 234))}" cy="{n(rnd.uniform(188, 222))}" r="{n(rnd.uniform(.5, 1.5))}" fill="#fff6df" opacity=".7"/>' for _ in range(90)]
    c, b = clip(shape, [path(shape, 'url(#cr)'), path('M44 194C100 188 170 187 226 196', stroke='#ffe0a0', w=3, opacity=.6, filter='url(#b1)'), *cuts, *flour], ink)
    return defs + c, b, ((187, 226), (185, 228), (187, 227))


def bat():
    """金属バット。鐘がホームランになりやすい。"""
    ink = '#1a1e2a'
    shape = 'M36 200C60 200 84 200 104 197C130 193 146 189 176 188H222C234 188 239 196 239 206.5C239 217 234 225 222 225H176C146 224 130 220 104 216C84 213 60 213 36 213Z'
    defs = [linear('al', 0, 188, 0, 225, [(0, '#9aa4b6'), (.18, '#ffffff'), (.36, '#d2d9e4'), (.62, '#8590a6'), (.85, '#4e586e'), (1, '#8892a8')]),
            linear('gr', 0, 198, 0, 215, [(0, '#5a5f6c'), (.4, '#262a34'), (1, '#0c0e14')])]
    grip = [path('M34 196H92V218H34Z', 'url(#gr)')] + [path(f'M{x} 216L{x + 7} 197', stroke='#6d7280', w=1.2) for x in range(34, 92, 7)]
    logo = [path(d(text('MMOBPG', 'sans', 900, (145, 201, 34, 11), warp=lambda x, y: (x - (y - 206) * .25, y))), '#c8202c')]
    c, b = clip(shape, [path(shape, 'url(#al)'), *grip, path('M92 190H98V224H92Z', '#c8202c'), path('M212 186H217V228H212ZM221 186H223V228H221Z', '#c8202c'), *logo], ink)
    knob = [path('M36 195C29 195 28 200 28 206.5C28 213 29 218 36 218C39 218 40 214 40 206.5C40 199 39 195 36 195Z', 'url(#gr)', ink, 2.4)]
    return defs + c, b + knob, ((200, 213), (193, 220), (188, 225))


def toy():
    """ピコピコハンマー。"""
    ink = '#5a0a12'
    defs = [linear('rd', 0, 178, 0, 235, [(0, '#ff8a7a'), (.3, '#f0323c'), (.8, '#b8101e'), (1, '#7a0814')]),
            linear('yl', 0, 182, 0, 231, [(0, '#fff6b0'), (.35, '#ffd92e'), (.8, '#e09a10'), (1, '#a86808')])]
    b = [path('M124 224H144V257H124Z', '#ffd92e', '#5a3a08', 2.6), path('M128 226V256', stroke='#fff6b0', w=2, opacity=.8)]     # 柄
    fold = ['M90 190']                                    # 蛇腹
    for i in range(6):
        fold.append(f'L{n(90 + i * 15 + 7.5)} 183L{90 + i * 15 + 15} 190')
    fold.append('V223')
    for i in range(6):
        fold.append(f'L{n(180 - i * 15 - 7.5)} 230L{180 - i * 15 - 15} 223')
    b.append(path(''.join(fold) + 'Z', 'url(#yl)', '#5a3a08', 2.6))
    b += [path(f'M{90 + i * 7.5} {190 if i % 2 == 0 else 183}V{223 if i % 2 == 0 else 230}', stroke='#a86808' if i % 2 == 0 else '#fffbd0', w=1.5, opacity=.8)
          for i in range(1, 12)]
    for q, flip in ((0, 1), (267, -1)):                   # 両側の頭
        b.append(group([path('M97 184C97 180 94 178 90 178H42C32 178 28 190 28 206.5C28 223 32 235 42 235H90C94 235 97 233 97 229Z', 'url(#rd)', ink, 3),
                        path('M44 184H88', stroke='#ffd0c8', w=3.4, opacity=.8), path('M40 180C35 188 35 225 40 233', stroke=ink, w=1.4, opacity=.7),
                        path('M90 179V234', stroke=ink, w=1.4, opacity=.6)], transform=f'translate({q} 0) scale({flip} 1)'))
    return defs, b, ((178, 235), (184, 226), (178, 235))


def paw():
    """猫の手。年末なので借りてきた。"""
    ink = '#4a2c1a'
    shape = ('M30 192C70 189 120 189 160 188C172 180 188 176 202 177C210 172 222 175 224 183C234 183 241 192 237 200C242 206 241 216 234 219'
             'C234 229 224 236 214 232C206 239 194 238 188 233C176 233 168 229 160 225C120 226 70 226 30 223C26 214 26 202 30 192Z')
    defs = [linear('fu', 0, 176, 0, 238, [(0, '#ffffff'), (.5, '#fff6e8'), (1, '#d9c4a8')]),
            linear('pk', 0, 180, 0, 232, [(0, '#ffc4cc'), (1, '#f0788c')])]
    pads = [path('M196 194C206 190 215 197 214 207C215 217 206 224 196 220C186 218 180 213 181 207C180 201 187 196 196 194Z', 'url(#pk)', '#b04a5e', 1.6)]
    pads += [f'<ellipse cx="{x}" cy="{y}" rx="6.4" ry="4.9" transform="rotate({a} {x} {y})" fill="url(#pk)" stroke="#b04a5e" stroke-width="1.5"/>'
             for x, y, a in ((210, 184.5, -35), (226, 194, -12), (227, 211, 14), (212, 226, 38))]
    fur = [path('M96 180C104 196 118 200 132 196C142 192 148 186 150 180Z', '#e8963c'), path('M28 180C30 200 40 212 56 210C68 206 66 190 70 180Z', '#4a3a34'),
           path('M100 240C104 222 116 214 128 218C140 222 144 230 146 240Z', '#4a3a34')]
    fur += [path(f'M{x} {y}l5 {a}M{x + 5} {y + 1}l5 {a}', stroke='#c9ae8c', w=1.2) for x, y, a in
            ((84, 200, 3), (112, 210, 3), (156, 198, 3), (166, 218, -3), (54, 217, 2), (150, 214, 2))]
    c, b = clip(shape, [path(shape, 'url(#fu)'), *fur, *pads], ink)
    return defs + c, b, ((191, 224), (189, 226), (178, 235))


def radish():
    """大根。葉つき。"""
    ink = '#4a5a3a'
    shape = 'M62 186C78 180 110 181 140 184C176 187 210 194 230 202C238 205 240 208 236 210C214 220 176 228 140 231C110 234 78 234 62 228C54 220 54 194 62 186Z'
    defs = [linear('wh', 0, 180, 0, 234, [(0, '#ffffff'), (.5, '#fbfbf2'), (1, '#c3c9b4')]),
            linear('gn', 54, 0, 120, 0, [(0, '#8fc24a'), (1, '#b6dc7a', 0)]), linear('lf', 0, 160, 0, 250, [(0, '#7cc83c'), (1, '#2f7a22')])]
    marks = [path(f'M{x} {y}q{w / 2} 1.6 {w} 0', stroke='#a9b096', w=1.3) for x, y, w in
             ((106, 196, 14), (118, 218, 16), (152, 194, 12), (160, 216, 15), (176, 204, 12), (94, 210, 10), (214, 208, 8), (150, 206, 8))]
    c, b = clip(shape, [path(shape, 'url(#wh)'), path('M50 170H130V240H50Z', 'url(#gn)'), *marks, path('M74 189C110 185 160 190 206 200', stroke='#fff', w=4)], ink)
    leaf = 'M0 -2L-8 -2.4C-7 -8 -14 -9 -15 -3C-15 -11 -24 -12 -24 -3C-26 -11 -38 -9 -38 0C-38 9 -26 11 -24 3C-24 12 -15 11 -15 3C-14 9 -7 8 -8 2.4L0 2Z'
    leaves = [group([path(leaf, 'url(#lf2)', '#1c4a14', 2), path('M0 0H-32M-9 0L-11 -4M-9 0L-11 4M-17 0L-20 -5M-17 0L-20 5', stroke='#dff2b0', w=1.4)],
                    transform=f'translate(62 {y}) rotate({a}) scale({s})') for y, a, s in ((197, 34, .92), (217, -34, .92), (207, 0, .88))]
    defs.append('<linearGradient id="lf2" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7cc83c"/><stop offset="1" stop-color="#2f7a22"/></linearGradient>')
    return defs + c, leaves + b, ((183, 231), (184, 231), (190, 224))


# (着せ替えの名前, 描く関数)。並びが、サーフェスと animation の番号になる。名前はあとから変えない
RAMS = [('いつもの撞木', log), ('冷凍マグロ', tuna), ('海老天', shrimp), ('フランスパン', bread), ('金属バット', bat),
        ('ピコピコハンマー', toy), ('猫の手', paw), ('大根', radish)]


def draw(k):
    defs, body, edges = RAMS[k][1]()
    x, y, w, h = VIEW
    return svg((w, h), defs, [group(body + tied(edges), transform=f'translate({-x} {-y})')])
