"""鐘を撞いたときに重ねるエフェクト。どれも 1 枚だけ描き、登場と消え際は surfaces.txt の定義で作る。"""
import math
import random

from pen import blur, brush, d, group, linear, n, path, poly, radial, spline, svg, text


def layers(t, *ls):
    """同じ文字を、外側の縁から順に重ねる。ls は (塗り, 縁の色, 縁の太さ, dx, dy)。"""
    p, out = d(t), []
    for f, s, w, dx, dy in ls:
        move = f'translate({dx} {dy})'
        if s:
            out.append(path(p, s, s, w, transform=move))
        if f != s:                      # 縁と塗りを分ける（輪郭の重なったところの線が、文字の中に出ないように）
            out.append(path(p, f, transform=move))
    return out


def star(cx, cy, r, q, k, a=-90, fill='#fff', stroke=None, w=1, **kw):
    pts = [(cx + (r if i % 2 == 0 else q) * math.cos(math.radians(a + 180 * i / k)),
            cy + (r if i % 2 == 0 else q) * math.sin(math.radians(a + 180 * i / k))) for i in range(2 * k)]
    return path(poly(pts), fill, stroke, w, **kw)


def spark(x, y, r, c='#fff'):
    """十字の光。"""
    return path(f'M{x} {y - r}Q{x} {y} {x + r} {y}Q{x} {y} {x} {y + r}Q{x} {y} {x - r} {y}Q{x} {y} {x} {y - r}Z', c)


def petal(cx, cy, a, r, w, fill, stroke, sw=1):
    """蓮の花びら。(cx, cy) から角度 a（度）へ長さ r。"""
    return path(f'M0 0C{n(-w)} {n(-r * .3)} {n(-w)} {n(-r * .72)} 0 {n(-r)}C{n(w)} {n(-r * .72)} {n(w)} {n(-r * .3)} 0 0Z',
                fill, stroke, sw, transform=f'translate({n(cx)} {n(cy)}) rotate({n(a)})')


def flower(cx, cy, s, ids=('pb', 'pf'), stroke='#8d3f74'):
    """横から見た蓮。奥の花びらから順に重ねる。"""
    out = []
    for f, rs in ((ids[0], ((-74, 24), (74, 24), (-50, 28), (50, 28), (-24, 31), (24, 31), (0, 33))),
                  (ids[1], ((-62, 19), (62, 19), (-34, 23), (34, 23), (0, 25)))):
        out += [petal(0, 0, a, r, r * .34, f'url(#{f})', stroke, 1.1) for a, r in rs]
    return group(out, transform=f'translate({cx} {cy}) scale({s})')


def cloud(x, y, s, flip=1):
    """渦を巻く瑞雲。"""
    body = 'M-30 12C-38 12 -40 1 -31 -1C-33 -11 -19 -15 -14 -7C-11 -19 7 -20 9 -7C17 -13 29 -7 25 2C34 3 33 12 26 12Z'
    curl = 'M-14 -7C-9 -4 -10 4 -16 4C-21 4 -21 -2 -17 -2M9 -7C14 -3 12 5 5 5C0 5 0 -2 5 -1.5M25 2C24 7 17 8 16 4'
    return group([path(body, 'url(#cl)', '#5c4a68', 1.7), path(curl, stroke='#8f7ba0', w=1.5)],
                 transform=f'translate({x} {y}) scale({n(s * flip)} {s})')


# ---- 2001 ごーん゛ ---------------------------------------------------------
def goon():
    st = [[(13, 45, 9), (28, 42, 12), (47, 41, 11), (66, 37, 13)],                       # こ
          [(20, 112, 7), (17, 122, 13), (32, 131, 13), (52, 131, 13), (73, 122, 6)],
          [(35, 14, 10), (42, 27, 7)], [(53, 10, 10), (59, 23, 6)],                      # 濁点
          [(62, 82, 13), (80, 78, 10), (103, 78, 14)],                                   # ー
          [(135, 15, 9), (130, 40, 13), (121, 76, 12), (112, 121, 10), (113, 119, 9), (124, 95, 9), (137, 84, 11),
           (144, 95, 12), (143, 113, 11), (153, 125, 12), (167, 115, 9), (173, 97, 4)],  # ん
          [(166, 51, 12), (174, 65, 7)], [(185, 43, 11), (191, 57, 6)]]                  # なぜか、んにも濁点
    p = [brush(s, 14) for s in st]
    rnd = random.Random(108)
    # 飛び散った墨
    for x, y in ((74, 44), (77, 118), (110, 79), (176, 90), (108, 130), (12, 124), (197, 62)):
        for _ in range(4):
            r = rnd.uniform(.7, 2.1)
            u, v = x + rnd.uniform(-5, 5), y + rnd.uniform(-7, 7)
            p.append(f'M{n(u - r)} {n(v)}a{n(r)} {n(r)} 0 1 0 {n(2 * r)} 0a{n(r)} {n(r)} 0 1 0 {n(-2 * r)} 0Z')
    a = ''.join(p)
    defs = [linear('ink', 0, 0, 0, 150, [(0, '#2b2a33'), (.5, '#0c0b10'), (1, '#1d1a24')]),
            f'<clipPath id="k"><path d="{a}" clip-rule="nonzero"/></clipPath>']
    # かすれ。筆の毛の筋を、線の終わりのほうに入れる
    dry = []
    for s, share in ((st[0], .55), (st[1], .6), (st[4], .5), (st[5], .8)):
        c = spline(s, 14)
        for o in (-.3, -.1, .12, .3):
            q = c[int(len(c) * (share + rnd.uniform(-.06, .1))):-2]
            pts = []
            for (x, y, w), (x1, y1, _) in zip(q, q[1:]):
                t = math.atan2(y1 - y, x1 - x)
                pts.append((x - math.sin(t) * w * o, y + math.cos(t) * w * o))
            if len(pts) > 3:
                dry.append(path(poly(pts, False), stroke='#d8d3c8', w=.7, opacity=.75))
    seal = [path('M166 128H190V149H166Z', '#c5281f', '#fff', 2.4), path('M168 130H188V147H168Z', stroke='#fbe9dc', w=.9),
            path(d(text('百八', 'serif', 900, (169.5, 132.5, 17, 12))), '#fff4ea')]
    return (200, 150), defs, [path(a, '#fffdf6', '#fffdf6', 6.5), path(a, 'url(#ink)'), group(dry, clip_path='url(#k)'),
                              *seal]


# ---- 2011 涅槃状態!! --------------------------------------------------------
def nirvana():
    rnd = random.Random(8)
    pts = []
    for i in range(32):
        t = math.radians(i * 360 / 32 - 90)
        q = rnd.uniform(.92, 1) if i % 2 == 0 else .72
        pts.append((100 + 98 * q * math.cos(t), 75 + 73 * q * math.sin(t)))
    defs = [radial('bg', 100, 75, 95, [(0, '#fffbd0'), (.4, '#ffd95c'), (.75, '#ff8fb4'), (1, '#e0489a')]),
            linear('pt', 0, -62, 0, 0, [(0, '#ff9fcb'), (.6, '#ffe3ee'), (1, '#fff8d8')]),
            linear('t1', 0, 24, 0, 74, [(0, '#fffde0'), (.48, '#ffe04a'), (.52, '#ffae1c'), (1, '#ff6a2a')]),
            linear('t2', 0, 82, 0, 128, [(0, '#f4ffd0'), (.48, '#c4f03c'), (.52, '#6fce35'), (1, '#1f9a55')])]
    out = [path(poly(pts), 'url(#bg)', '#7a1f70', 3)]
    for i in range(24):
        a, b = math.radians(i * 15), math.radians(i * 15 + 6)
        out.append(path(f'M100 75L{n(100 + 68 * math.cos(a))} {n(75 + 50 * math.sin(a))}'
                        f'L{n(100 + 68 * math.cos(b))} {n(75 + 50 * math.sin(b))}Z', '#fff', opacity=.6))
    out.append(group([petal(0, 0, i * 30 + 15, 62, 13, 'url(#pt)', '#c8508e', 1.2) for i in range(12)],
                     transform='translate(100 75) scale(1.18 .92)', opacity=.9))

    def bulge(x, y):
        u = (x - 100) / 100
        return x, 75 + (y - 75) * (1.16 - .34 * u * u) - 3 * u
    for s, box, f in (('涅槃', (44, 24, 112, 50), 't1'), ('状態!!', (27, 80, 146, 45), 't2')):
        out += layers(text(s, 'serif', 900, box, warp=bulge), ('#47104f', '#47104f', 9, 1.5, 2),
                      ('#fff', '#fff', 5, 0, 0), (f'url(#{f})', '#5a1560', 1.1, 0, 0))
    return (200, 150), defs, out + [spark(36, 38, 9), spark(166, 32, 11), spark(176, 104, 7), spark(22, 92, 6)]


# ---- 2021 SSR のカード枠 -----------------------------------------------------
def card():
    # 窓は、寺の花頭窓（かとうまど）の形
    half = [(0, 27), (8, 34), (20, 38), (33, 40), (42, 47), (49, 55), (60, 60), (64, 72), (64, 100), (65, 150), (67, 200),
            (70, 244)]
    win = spline(half, 6)
    ring = [(100 + x, y) for x, y in win] + [(100 - x, y) for x, y in win[::-1]]
    hole = poly(ring)
    frame = 'M12 1.5H188A10.5 10.5 0 0 1 198.5 12V288A10.5 10.5 0 0 1 188 298.5H12A10.5 10.5 0 0 1 1.5 288V12A10.5 10.5 0 0 1 12 1.5Z'
    inner = 'M14 8H186A6 6 0 0 1 192 14V286A6 6 0 0 1 186 292H14A6 6 0 0 1 8 286V14A6 6 0 0 1 14 8Z'
    gold = [(0, '#fff6cf'), (.22, '#e3b34c'), (.42, '#8f5d1b'), (.55, '#ffe9a0'), (.78, '#c18a2f'), (1, '#6f4514')]
    defs = [linear('au', 0, 0, 200, 300, gold), linear('au2', 0, 0, 0, 24, gold),
            linear('holo', 0, 0, 200, 300, [(0, '#8ff0e4'), (.14, '#b9a8ff'), (.28, '#ffa9d8'), (.42, '#ffe39a'),
                                            (.56, '#a4f5b4'), (.70, '#8fd4ff'), (.84, '#d9a4ff'), (1, '#ffb6b0')]),
            linear('pb', 0, -33, 0, 0, [(0, '#f07ab4'), (1, '#ffe1ee')]),
            linear('pf', 0, -25, 0, 0, [(0, '#ffb4d6'), (.7, '#fff3f8'), (1, '#fff2b8')]),
            linear('cl', 0, -18, 0, 12, [(0, '#fff'), (1, '#cbb9e0')]),
            linear('red', 0, 6, 0, 42, [(0, '#ff6a5a'), (.5, '#c3142b'), (1, '#6a0620')]),
            linear('np', 0, 262, 0, 288, [(0, '#4b3a66'), (.48, '#1b1230'), (.52, '#0b0616'), (1, '#33204f')]),
            linear('nt', 0, 264, 0, 286, [(0, '#fffbe6'), (1, '#ffd873')]),
            f'<clipPath id="f"><path d="{inner}{hole}" clip-rule="evenodd"/></clipPath>', blur('b3', 3)]
    foil = [path(inner, 'url(#holo)')]
    for row in range(32):                                   # 青海波
        for col in range(-1, 12):
            x, y = col * 18 + (row % 2) * 9, 8 + row * 9.4
            foil.append(''.join(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r}" fill="{f}" stroke="#fff" stroke-width=".8" '
                                f'stroke-opacity=".75"/>' for r, f in ((9, 'none'), (5.6, 'none'), (2.4, 'none'))))
    for x, w, o in ((-30, 26, .5), (40, 10, .45), (120, 34, .38), (205, 14, .5)):       # 斜めの光
        foil.append(path(f'M{x} 300L{x + 120} 0H{x + 120 + w}L{x + w} 300Z', '#fff', opacity=o))
    foil.append(path(hole, stroke='#2b1240', w=11, opacity=.55, filter='url(#b3)'))
    out = [path(frame + inner + 'Z', 'url(#au)', '#3a2209', 1.4, fill_rule='evenodd'),
           group(foil, clip_path='url(#f)'), path(inner, stroke='#4a2c0c', w=1.1),
           path(hole, stroke='#3a2209', w=7.5), path(hole, stroke='url(#au)', w=5.2), path(hole, stroke='#fff6d4', w=1)]
    # 飾り紐と鈴
    for s in (1, -1):
        side = [path('M20 96C9 118 31 134 20 156C10 176 30 186 20 204', stroke='#6b1020', w=5),
                path('M20 96C9 118 31 134 20 156C10 176 30 186 20 204', stroke='#e8414d', w=2.8),
                path('M20 96C31 118 9 134 20 156C30 176 10 186 20 204', stroke='#6b1020', w=5),
                path('M20 96C31 118 9 134 20 156C30 176 10 186 20 204', stroke='#ff7a72', w=2.8)]
        for y in (96, 156, 208):
            side += [f'<circle cx="20" cy="{y}" r="6.6" fill="url(#au3)" stroke="#4a2c0c" stroke-width="1.3"/>',
                     path(f'M13.6 {y + 1}H26.4M20 {y + 1}V{y + 5.4}', stroke='#4a2c0c', w=1.2)]
        out.append(group(side, transform='' if s == 1 else 'translate(200 0) scale(-1 1)'))
    defs.append('<radialGradient id="au3" cx=".36" cy=".3" r=".75"><stop offset="0" stop-color="#fffbe0"/>'
                '<stop offset=".5" stop-color="#eebb4a"/><stop offset="1" stop-color="#93601a"/></radialGradient>')
    out += [flower(27, 262, 1.02), flower(173, 262, 1.02), cloud(32, 279, .78), cloud(168, 279, .78, -1)]
    # 銘板
    plate = 'M46 259H154L163 272L154 285H46L37 272Z'
    out += [path(plate, 'url(#np)', '#3a2209', 5.4), path(plate, 'url(#np)', 'url(#au)', 3)]
    out += layers(text('梵鐘', 'serif', 900, (77, 262.6, 46, 19)), ('#000', '#000', 2.6, .6, .8),
                  ('url(#nt)', None, 1, 0, 0))
    out += [star(56, 272, 5, 2.1, 4, fill='#ffe08a'), star(144, 272, 5, 2.1, 4, fill='#ffe08a')]
    # レア度
    shield = 'M7 9C24 3 40 3 57 9L55 33C49 40 40 43 32 46C24 43 15 40 9 33Z'
    out += [path(shield, 'url(#red)', '#3a2209', 5.6), path(shield, 'url(#red)', 'url(#au)', 3.2),
            path('M11 12C25 7.5 39 7.5 53 12L52 21C38 17 26 17 12 21Z', '#fff', opacity=.3)]
    out += layers(text('SSR', 'serif', 900, (13, 14.5, 38, 18)), ('#4b0512', '#4b0512', 3, .5, .9),
                  ('url(#nt)', None, 1, 0, 0))
    for i in range(5):
        out.append(star(117 + i * 15.4, 18.5, 7.6, 3.5, 5, fill='url(#au3)', stroke='#5a3209', w=1.3))
    return (200, 300), defs, out + [spark(47, 8, 8), spark(150, 40, 9), spark(37, 236, 8), spark(170, 224, 7),
                                    spark(183, 12, 5)]


# ---- 2031 GREAT ------------------------------------------------------------
def great():
    def w(x, y):
        u = (x - 100) / 100
        return x - (y - 38) * .16, 38 + (y - 38) * (.86 + .22 * abs(u)) - 3 * u
    t = text('GREAT', 'sans', 900, (17, 12, 166, 50), track=-.03, warp=w)
    defs = [linear('g', 0, 10, 0, 66, [(0, '#fffef0'), (.3, '#ffe976'), (.5, '#f7b51e'), (.52, '#c96f0a'),
                                       (.78, '#ffb52e'), (1, '#fff0a0')]),
            linear('e', 0, 6, 0, 72, [(0, '#ff5b3a'), (1, '#8a0f3c')]), f'<clipPath id="k"><path d="{d(t)}"/></clipPath>']
    out = [path(''.join(f'M{n(100 + 60 * math.cos(a))} {n(38 + 16 * math.sin(a))}'
                        f'L{n(100 + 99 * math.cos(a - .05))} {n(38 + 37 * math.sin(a - .05))}'
                        f'L{n(100 + 99 * math.cos(a + .05))} {n(38 + 37 * math.sin(a + .05))}Z'
                        for a in (i * math.pi / 14 for i in range(28))), '#ffd84a', '#e07b10', .8)]
    out += layers(t, ('#3a0a1e', '#3a0a1e', 14, 1, 2.4), ('url(#e)', 'url(#e)', 10, 0, 0), ('#fff', '#fff', 5, 0, 0),
                  ('url(#g)', '#7a3a05', 1.2, 0, 0))
    out.append(group([path('M0 0H200V24C130 36 60 20 0 32Z', '#fff', opacity=.38)], clip_path='url(#k)'))
    return (200, 76), defs, out + [spark(32, 14, 10), spark(176, 56, 9), spark(146, 12, 6)]


# ---- 2041 FATALITY ---------------------------------------------------------
def fatality():
    """血文字を、刃の筋で上下に斬ってずらす。"""
    t = text('FATALITY', 'serif', 900, (12, 32, 176, 52), track=-.04,
             warp=lambda x, y: (x, 58 + (y - 58) * (.84 + .5 * ((x - 100) / 100) ** 2)))
    # 字の足から垂れる血
    rnd = random.Random(13)
    drip, used = '', []
    for c in t:
        y = max(q[1] for q in c)
        foot = [q[0] for q in c if q[1] > y - .8]
        x = (min(foot) + max(foot)) / 2
        if y < 70 or any(abs(x - u) < 9 for u in used):
            continue
        used.append(x)
        k = rnd.uniform(8, 21)
        drip += (f'M{n(x - 3.4)} {n(y - 1.5)}C{n(x - 1.6)} {n(y + 1)} {n(x - 1.5)} {n(y + k * .5)} {n(x - 2.1)} {n(y + k)}'
                 f'A2.1 2.4 0 1 0 {n(x + 2.1)} {n(y + k)}C{n(x + 1.5)} {n(y + k * .5)} {n(x + 1.6)} {n(y + 1)} {n(x + 3.4)} {n(y - 1.5)}Z')
    p = d(t) + drip

    def cut(x):
        return 88 - x * .30
    defs = [linear('r', 0, 26, 0, 106, [(0, '#ffcf4a'), (.28, '#ff5a1f'), (.55, '#d00d18'), (1, '#6c0010')]),
            linear('bl', 0, 98, 200, 22, [(0, '#fff', 0), (.2, '#ffd9b0'), (.5, '#fff'), (.8, '#ffd9b0'), (1, '#fff', 0)]),
            f'<clipPath id="u"><path d="M-9 -9H209V{n(cut(209))}L-9 {n(cut(-9))}Z"/></clipPath>',
            f'<clipPath id="l"><path d="M-9 {n(cut(-9))}L209 {n(cut(209))}V130H-9Z"/></clipPath>', blur('b2', 2.4)]
    word = [path(p, '#16000a', '#16000a', 8), path(p, '#ffb63d', '#ffb63d', 2.8), path(p, 'url(#r)')]
    out = [group([group(word, clip_path='url(#u)')], transform='translate(3.5 -3.6)'),
           group([group(word, clip_path='url(#l)')], transform='translate(-3 2.4)')]
    slash = 'M8 88.5Q100 55.5 192 27.5Q102 61.5 8 88.5Z'
    out += [path(slash, '#ff3a1c', '#ff3a1c', 5, filter='url(#b2)'), path(slash, 'url(#bl)', 'url(#bl)', 1.6)]
    for x, y, r in ((168, 18, 2.6), (182, 13, 1.7), (156, 14, 1.4), (190, 21, 1.3), (22, 101, 2.4), (10, 104, 1.5), (32, 107, 1.3)):
        out.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#d00d18" stroke="#3a0008" stroke-width=".8"/>')
    return (200, 115), defs, out


# ---- 2051 ホームラン ---------------------------------------------------------
def homerun():
    def w(x, y):                                            # 右へ行くほど大きく、上へ
        u = x / 200
        return x, 47 - 21 * u + (y - 34) * (.72 + .5 * u)
    t = text('ホームラン', 'sans', 900, (10, 16, 156, 34), track=-.05, warp=w)
    defs = [linear('o', 0, 4, 0, 62, [(0, '#fff9b8'), (.45, '#ffd21f'), (1, '#ff7a00')]),
            linear('tr', 0, 66, 190, 14, [(0, '#ff3b2f', 0), (.5, '#ff7a1f'), (1, '#ffe76a')]),
            '<radialGradient id="ball" cx=".38" cy=".32" r=".8"><stop offset="0" stop-color="#fff"/>'
            '<stop offset=".7" stop-color="#efe8dc"/><stop offset="1" stop-color="#b3a48f"/></radialGradient>']
    out = [path('M2 68C80 66 150 50 178 21L190 27C160 58 80 71 2 68Z', 'url(#tr)')]
    out += layers(t, ('#15245e', '#15245e', 10, .8, 2), ('#e0202c', '#e0202c', 7.4, 0, 0), ('#fff', '#fff', 3.6, 0, 0),
                  ('url(#o)', None, 1, 0, 0))
    out += ['<circle cx="184" cy="16" r="12.5" fill="url(#ball)" stroke="#15245e" stroke-width="2"/>',
            path('M176 7C181 12 181 20 176 25.5M192.5 7.5C187.5 12 187.5 20 192 25', stroke='#d8232e', w=1.4),
            path('M177.4 10.5l3-1M179 14.6l3-.2M179 18.8l3 .5M177.4 22.6l2.8 1.3', stroke='#d8232e', w=1),
            spark(164, 60, 7, '#ffe76a')]
    return (200, 72), defs, out


# ---- 2061 フルコンボ!! --------------------------------------------------------
def combo():
    def w(x, y):
        return x, y - 7 * math.sin(math.pi * x / 200)
    t = text('フルコンボ!!', 'sans', 900, (10, 17, 180, 34), track=-.04, warp=w)
    defs = [linear('rb', 8, 0, 192, 0, [(0, '#ff4f8b'), (.2, '#ff9a2e'), (.4, '#ffe92e'), (.6, '#4be36a'), (.8, '#2fb9ff'),
                                        (1, '#a86bff')]),
            linear('sh', 0, 8, 0, 48, [(0, '#fff', .85), (.45, '#fff', .15), (.5, '#fff', 0), (1, '#fff', .25)])]
    out = layers(t, ('#1a1048', '#1a1048', 11, .6, 2), ('#fff', '#fff', 6.4, 0, 0), ('#1a1048', '#1a1048', 2.8, 0, 0),
                 ('url(#rb)', None, 1, 0, 0), ('url(#sh)', None, 1, 0, 0))
    c = text('108 COMBO', 'sans', 900, (62, 54, 76, 11))
    out += layers(c, ('#1a1048', '#1a1048', 5.4, .4, .8), ('#ffe92e', None, 1, 0, 0))
    out += [spark(14, 12, 8), spark(186, 50, 8), spark(150, 8, 6), spark(48, 58, 5)]
    return (200, 70), defs, out


# ---- 2071 108煩悩退散! --------------------------------------------------------
def dispel():
    a = text('108煩悩', 'serif', 900, (12, 10, 176, 43), track=-.02, warp=lambda x, y: (x - (y - 32) * .18, y - (x - 100) * .035))
    b = text('退散!', 'serif', 900, (58, 60, 128, 45), track=-.02, warp=lambda x, y: (x - (y - 82) * .18, y - (x - 100) * .035))
    defs = [linear('r', 0, 8, 0, 56, [(0, '#ffb09a'), (.45, '#ec1c2c'), (.5, '#a80520'), (1, '#ff5a3c')]),
            linear('s', 0, 56, 0, 106, [(0, '#fff'), (.45, '#b7d0f2'), (.5, '#5d7fb8'), (.8, '#dcebff'), (1, '#8fabd6')])]
    out = layers(a, ('#1d0710', '#1d0710', 9, 1.6, 2.4), ('#ffd45a', '#ffd45a', 4.6, 0, 0), ('url(#r)', '#5b0312', 1, 0, 0))
    out += layers(b, ('#0b1638', '#0b1638', 9, 1.6, 2.4), ('#fff', '#fff', 4.4, 0, 0), ('url(#s)', '#1c2f62', 1, 0, 0))
    # 退散していく煩悩
    for x, y, s, r in ((27, 74, 1, -12), (43, 95, .72, 10), (12, 98, .56, -20)):
        out.append(group([path('M-9 6C-12 -5 -5 -10 1 -10C8 -10 11 -4 9 2C14 1 15 7 21 6C15 13 7 12 3 10C-2 13 -7 11 -9 6Z',
                               '#b06ae0', '#2b0f45', 1.7),
                          path('M-6 -9L-6.5 -14L-1.5 -10.4M4 -10L7 -14L8.4 -7', '#ffd45a', '#2b0f45', 1.2),
                          path('M-5 -3.6L-1.4 -2M5 -3.6L1.8 -2M-3 4.2Q0 1.6 3 4.2', stroke='#2b0f45', w=1.4),
                          path('M-6.4 1C-8 4 -4.6 4.4 -5.6 1.4Z', '#9fe8ff')],
                         transform=f'translate({x} {y}) rotate({r}) scale({-s} {s})'))
    return (200, 118), defs, out + [spark(182, 12, 9), spark(20, 12, 7), spark(192, 58, 6)]


# ---- 2081 応答なし -----------------------------------------------------------
def label(s, x, y, h, fill, weight=700, name='sans', width=None, anchor='l'):
    """小さな文字。y は上端、h は高さ。幅は字の送りに合わせる。"""
    t = text(s, name, weight, (0, 0, 1000, 100))
    w = width or h * len(s) * 1.04
    x -= {'l': 0, 'c': w / 2, 'r': w}[anchor]
    return path(d([[(x + px * w / 1000, y + py * h / 100) for px, py in c] for c in t]), fill)


def frozen():
    defs = [linear('w', 0, 2, 0, 26, [(0, '#ffffff'), (1, '#e6e9f2')]), blur('b3', 2.6)]
    out = [path('M9 8H193V108H9Z', '#000', opacity=.5, filter='url(#b3)'),
           path('M5 9A6 6 0 0 1 11 3H187A6 6 0 0 1 193 9V98A6 6 0 0 1 187 104H11A6 6 0 0 1 5 98Z', '#fbfbfd', '#5a6072', 1.6),
           path('M5.8 9A5.2 5.2 0 0 1 11 3.8H187A5.2 5.2 0 0 1 192.2 9V23H5.8Z', 'url(#w)'),
           label('煩悩.exe', 13, 8.4, 10, '#2a2f3d', width=48),
           path('M177.5 9.5L185.5 17.5M185.5 9.5L177.5 17.5', stroke='#2a2f3d', w=1.5),
           '<circle cx="27" cy="46" r="13" fill="#d92b3a" stroke="#8c0f1f" stroke-width="1.4"/>',
           path('M21.6 40.6L32.4 51.4M32.4 40.6L21.6 51.4', stroke='#fff', w=3.4),
           label('煩悩.exe は', 48, 33, 12, '#1a1d28', width=66), label('応答していません', 48, 50, 12.4, '#1a1d28', width=112)]
    for x, w, f, st, s, c in ((22, 74, '#2f6fdb', '#1c4a9c', '成仏させる', '#fff'),
                              (104, 74, '#eceef4', '#8a90a3', '来年まで待つ', '#1a1d28')):
        out += [path(f'M{x} 78A4 4 0 0 1 {x + 4} 74H{x + w - 4}A4 4 0 0 1 {x + w} 78V91A4 4 0 0 1 {x + w - 4} 95H{x + 4}'
                     f'A4 4 0 0 1 {x} 91Z', f, st, 1.3), label(s, x + w / 2, 79.6, 9.8, c, width=len(s) * 10.4, anchor='c')]
    return (200, 112), defs, out


# ---- 2091 来年を読み込み中（2092 は、伸びていくバーと「99%」） ------------------------------
BAR = (16, 38, 168, 12)


def loading():
    x, y, w, h = BAR
    out = [path('M10 2H190A8 8 0 0 1 198 10V60A8 8 0 0 1 190 68H10A8 8 0 0 1 2 60V10A8 8 0 0 1 10 2Z', '#101322', '#e7c465', 1.8,
                fill_opacity=.93),
           label('来年を読み込んでいます…', 100, 14, 13, '#fff', width=158, anchor='c'),
           path(f'M{x} {y}H{x + w}V{y + h}H{x}Z', '#262b45', '#8b93b8', 1.4),
           label('電源を切らないでください', 16, 55, 7.6, '#9aa3c9', width=94)]
    return (200, 70), [], out


def loading_bar():
    x, y, w, h = BAR
    defs = [linear('p', x, 0, x + w, 0, [(0, '#ff4d3d'), (.6, '#ffae2e'), (1, '#fff09a')])]
    out = [path(f'M{x + 1.5} {y + 1.5}H{x + w * .985}V{y + h - 1.5}H{x + 1.5}Z', 'url(#p)'),
           path(f'M{x + 1.5} {y + 3.6}H{x + w * .985}', stroke='#fff', w=1.8, opacity=.5),
           label('99%', 184, 53.4, 10, '#ffe27a', 900, width=25, anchor='r')]
    return (200, 70), defs, out


# ---- 2101 実績解除 -----------------------------------------------------------
def trophy():
    defs = [linear('p', 0, 0, 200, 0, [(0, '#2b3148'), (1, '#12141f')]),
            linear('au', 0, 8, 0, 42, [(0, '#fff3b0'), (.5, '#f0b93a'), (1, '#a5681a')])]
    pan = 'M8 2H192A6 6 0 0 1 198 8V44A6 6 0 0 1 192 50H8A6 6 0 0 1 2 44V8A6 6 0 0 1 8 2Z'
    out = [path(pan, 'url(#p)', '#e7c465', 1.8), path('M2.9 8A5 5 0 0 1 8 2.9H45V49.1H8A5 5 0 0 1 2.9 44Z', '#3b4468'),
           # 杯ではなく、鐘をあしらう
           path('M24 8.5A3.6 3.6 0 1 1 23.9 8.5M14.5 38C16.5 33 16 27 16.6 22.5C17.2 17.5 20.5 14.6 24 14.6C27.5 14.6 30.8 17.5 '
                '31.4 22.5C32 27 31.5 33 33.5 38Z', 'url(#au)', '#4a2c0c', 1.5),
           path('M16.4 24H31.6M15.8 31H32.2', stroke='#7a4a10', w=1.2),
           path('M12 42H36', stroke='#e7c465', w=2.2),
           label('実績を解除しました', 52, 9.5, 9, '#ffd76a', width=86), label('G 108', 192, 9.8, 8.4, '#c7cfee', width=23, anchor='r'),
           label('年末なのにひとりで鐘', 52, 25, 13, '#fff', width=138), spark(38, 10, 5)]
    return (200, 52), defs, out


# ---- 2111 成仏しました --------------------------------------------------------
def nirvana_end():
    defs = [linear('band', 0, 0, 0, 84, [(0, '#000', 0), (.22, '#000', .88), (.78, '#000', .88), (1, '#000', 0)]),
            linear('t', 0, 20, 0, 54, [(0, '#fff2bd'), (.6, '#d9a441'), (1, '#8a5a1c')]), blur('b4', 4),
            linear('side', 0, 0, 200, 0, [(0, '#000'), (.12, '#fff'), (.88, '#fff'), (1, '#000')]),
            '<mask id="m"><rect width="200" height="84" fill="url(#side)"/></mask>']
    t = text('成仏しました', 'serif', 700, (21, 23, 158, 26))
    return (200, 84), defs, ['<rect width="200" height="84" fill="url(#band)" mask="url(#m)"/>',
                             path(d(t), '#e8a53a', '#e8a53a', 3, opacity=.55, filter='url(#b4)'), path(d(t), 'url(#t)'),
                             path('M30 57H170', stroke='#b98a3a', w=.8, opacity=.8),
                             label('煩悩 108 を失いました', 100, 61.5, 8.4, '#d8ccb0', 600, 'serif', 96, 'c')]


# ---- 2121 MISS --------------------------------------------------------------
def miss():
    """撞き損ない。文字がひと文字ずつ傾いて落ちていく。"""
    defs = [linear('m', 0, 6, 0, 60, [(0, '#e8f1ff'), (.5, '#8fa6d6'), (1, '#4a5a94')])]
    out = []
    for ch, x, y, a, w in (('M', 30, 8, -7, 40), ('I', 76, 10, 5, 13), ('S', 96, 11, -4, 31), ('S', 137, 21, 19, 31)):
        t = text(ch, 'sans', 900, (0, 0, w, 40))
        out.append(group(layers(t, ('#1a2145', '#1a2145', 10, .8, 2), ('#fff', '#fff', 5, 0, 0), ('url(#m)', None, 1, 0, 0)),
                         transform=f'translate({x} {y}) rotate({a} {w / 2} 20)'))
    for x, y, h in ((20, 16, 14), (24, 38, 9), (185, 12, 16), (190, 36, 10)):
        out.append(path(f'M{x} {y}V{y + h}', stroke='#4a5a94', w=2.4))
    return (200, 80), defs, out


# ---- 2131 初日の出（フライング） ----------------------------------------------------
def sunrise():
    rays = ''.join(f'M100 128L{n(100 + 190 * math.cos(math.radians(a)))} {n(128 - 190 * math.sin(math.radians(a)))}'
                   f'L{n(100 + 190 * math.cos(math.radians(a + 7.5)))} {n(128 - 190 * math.sin(math.radians(a + 7.5)))}Z'
                   for a in range(0, 180, 15))
    defs = [linear('sky', 0, 4, 0, 146, [(0, '#5a2a82'), (.45, '#e8557a'), (.8, '#ffb54a'), (1, '#fff0a8')]),
            radial('sun', 100, 98, 34, [(0, '#fff7d0'), (.55, '#ff5a36'), (1, '#e0202c')]),
            linear('fj', 0, 84, 0, 146, [(0, '#4a5fae'), (1, '#1f2a5e')]),
            linear('t', 0, 14, 0, 62, [(0, '#fffde0'), (.5, '#ffe04a'), (1, '#ff9a1c')]),
            linear('cl', 0, -18, 0, 12, [(0, '#fff'), (1, '#ffd9c8')]),
            '<clipPath id="k"><path d="M10 3H190A8 8 0 0 1 198 11V138A8 8 0 0 1 190 146H10A8 8 0 0 1 2 138V11A8 8 0 0 1 10 3Z"/></clipPath>']
    box = 'M10 3H190A8 8 0 0 1 198 11V138A8 8 0 0 1 190 146H10A8 8 0 0 1 2 138V11A8 8 0 0 1 10 3Z'
    pic = ['<rect width="200" height="150" fill="url(#sky)"/>', path(rays, '#fff3b0', opacity=.32),
           '<circle cx="100" cy="98" r="31" fill="url(#sun)"/>',
           path('M-4 150C40 138 66 112 84 96L92 99L100 95L108 99L116 96C134 112 160 138 204 150Z', 'url(#fj)', '#141c46', 1.8),
           path('M72 107L84 96L92 99L100 95L108 99L116 96L128 107L120 105L113 112L105 105L98 113L90 106L82 111Z', '#fff'),
           cloud(28, 134, .9), cloud(174, 130, .8, -1)]
    out = [group(pic, clip_path='url(#k)'), path(box, stroke='#8a1020', w=4.2), path(box, stroke='#ffd76a', w=2)]
    for s, b in (('あけまして', (18, 13, 164, 28)), ('おめでとう', (30, 45, 140, 24))):
        out += layers(text(s, 'serif', 900, b), ('#6a0d26', '#6a0d26', 7, .8, 1.6), ('url(#t)', None, 1, 0, 0))
    # 審判の笛
    out.append(group([path('M0 0H88V21H0Z', '#ffe21f', '#1a1a1a', 2.4), label('フライング', 44, 4, 13, '#1a1a1a', 900, width=74, anchor='c')],
                     transform='translate(56 122) rotate(-5 44 10)'))
    return (200, 150), defs, out


# ---- 2141 広告 ---------------------------------------------------------------
def advert():
    """閉じるボタンが、やけに小さい。"""
    defs = [linear('b', 0, 2, 200, 98, [(0, '#fff36b'), (.55, '#ffc21f'), (1, '#ff8a1f')]),
            linear('r', 0, 66, 0, 90, [(0, '#ff6a4a'), (1, '#c40f24')])]
    out = [path('M3 3H197V97H3Z', 'url(#b)', '#5a2a08', 2)]
    for i in range(20):
        a = math.radians(i * 18)
        out.append(path(f'M100 40L{n(100 + 46 * math.cos(a))} {n(40 + 34 * math.sin(a))}L{n(100 + 46 * math.cos(a + .15))} '
                        f'{n(40 + 34 * math.sin(a + .15))}Z', '#fff', opacity=.4))
    out += [path('M4 4H27V15H4Z', '#fff', opacity=.85), label('広告', 6.4, 5.6, 7.6, '#555', width=17)]
    out += layers(text('その煩悩、', 'sans', 900, (34, 12, 92, 18)), ('#fff', '#fff', 4, 0, 0), ('#22120a', None, 1, 0, 0))
    out += layers(text('高く買います', 'sans', 900, (12, 36, 176, 25)), ('#5a0610', '#5a0610', 7, .8, 1.4), ('#fff', '#fff', 3.4, 0, 0),
                  ('#e01228', None, 1, 0, 0))
    out += [path('M42 72A6 6 0 0 1 48 66H152A6 6 0 0 1 158 72V85A6 6 0 0 1 152 91H48A6 6 0 0 1 42 85Z', 'url(#r)', '#5a0610', 1.8),
            label('今すぐ無料査定', 100, 72.4, 12, '#fff', 900, width=96, anchor='c'),
            path('M150 82L151 97L155 93.4L158.4 99L161.4 97.4L158.2 92L163 91Z', '#fff', '#111', 1.3),
            '<circle cx="190" cy="10" r="4" fill="#fff" stroke="#999" stroke-width=".7"/>',
            path('M188.4 8.4L191.6 11.6M191.6 8.4L188.4 11.6', stroke='#888', w=.9)]
    return (200, 100), defs, out


# ---- 2151 煩悩シュート（2152 鐘の中、2153 掛け声、2154〜2156 煩悩の球、2157 光、2220〜2225 パドル） -------------------
GOAL = (100, 178)                   # 穴の真ん中。球はここへ吸い込まれる


def exciting():
    """決め台詞。"""
    rnd = random.Random(151)
    pts = []
    for i in range(44):
        t, q = math.radians(i * 360 / 44 - 90), rnd.uniform(.9, 1) if i % 2 == 0 else .74
        pts.append((100 + 98 * q * math.cos(t), 68 + 66 * q * math.sin(t)))
    defs = [radial('bg', 100, 68, 98, [(0, '#fffde0'), (.45, '#ffe23a'), (.8, '#ff8a1f'), (1, '#e8203a')]),
            linear('t1', 0, 10, 0, 64, [(0, '#fff3a0'), (.45, '#ff5a2a'), (.5, '#d00d28'), (1, '#ff7a3c')]),
            linear('t2', 0, 66, 0, 106, [(0, '#e4fbff'), (.48, '#4cc4ff'), (.52, '#1767d8'), (1, '#4fb8ff')])]
    out = [path(poly(pts), 'url(#bg)', '#5a0a2a', 3)]

    def tilt(x, y):
        return x - (y - 68) * .14, y - (x - 100) * .07
    for s, box, f in (('超!', (62, 9, 82, 54), 't1'), ('エキサイティン!!', (14, 70, 172, 35), 't2')):
        out += layers(text(s, 'sans', 900, box, track=-.04, warp=tilt), ('#1a0a38', '#1a0a38', 10, 1.4, 2.2),
                      ('#fff', '#fff', 5, 0, 0), (f'url(#{f})', None, 1, 0, 0))
    return (200, 136), defs, out + [spark(34, 34, 10), spark(170, 30, 11), spark(180, 108, 7), spark(24, 108, 7)]


def goal():
    """鐘の腹に開いた、鐘の中へ続く穴と、上の札。"""
    x, y = GOAL
    defs = [radial('in', x, y + 4, 58, [(0, '#fff2a8'), (.12, '#d98a2a'), (.32, '#3c2a52'), (.7, '#120c24'), (1, '#05030c')]),
            linear('au', 0, y - 46, 0, y + 46, [(0, '#fff6cf'), (.4, '#d99a2c'), (.6, '#7a4a14'), (1, '#ffdf80')]),
            linear('fu', 0, 14, 0, 44, [(0, '#e8304a'), (1, '#8a0a24')])]
    out = [f'<ellipse cx="{x}" cy="{y}" rx="66" ry="45" fill="url(#in)" stroke="#2a1606" stroke-width="10"/>',
           f'<ellipse cx="{x}" cy="{y}" rx="66" ry="45" fill="none" stroke="url(#au)" stroke-width="7"/>']
    for k in (.8, .6, .42, .27):                        # 奥へ続く、鐘の内側の輪
        out.append(f'<ellipse cx="{x}" cy="{n(y + 4 * (1 - k))}" rx="{n(62 * k)}" ry="{n(41 * k)}" fill="none" '
                   f'stroke="#8fc4a8" stroke-width="1.3" opacity="{n(.25 + .5 * (1 - k))}"/>')
    for i in range(12):                                 # 縁の電球
        a = math.radians(i * 30 + 15)
        out.append(f'<circle cx="{n(x + 66 * math.cos(a))}" cy="{n(y + 45 * math.sin(a))}" r="2.6" '
                   f'fill="{"#fffbe0" if i % 2 else "#ff5a4a"}" stroke="#4a2c0c" stroke-width=".9"/>')
    out += [path('M12 14H188L181 29L188 44H12L19 29Z', 'url(#fu)', '#2a0610', 5), path('M12 14H188L181 29L188 44H12L19 29Z',
                                                                                 'url(#fu)', '#ffd76a', 2.2)]
    out += layers(text('108の煩悩を鐘のゴールに', 'sans', 900, (25, 21.5, 150, 15)), ('#3a0410', '#3a0410', 3, .4, .8),
                  ('#fff8dc', None, 1, 0, 0))
    return (200, 300), defs, out


def shoot():
    """掛け声。右へ行くほど大きくなる。"""
    def w(x, y):
        u = x / 200
        return x, 44 - 16 * u + (y - 30) * (.55 + .65 * u)
    t = text('シュゥゥゥーッ!!', 'sans', 900, (10, 12, 178, 36), track=-.06, warp=w)
    defs = [linear('t', 0, 6, 0, 62, [(0, '#fff'), (.5, '#8ff0ff'), (1, '#1f8ae8')]),
            linear('tr', 0, 0, 200, 0, [(0, '#3fd0ff', 0), (1, '#fff')])]
    out = [path(f'M0 {a}L196 {b}L196 {b + 3}Z', 'url(#tr)', opacity=.85) for a, b in ((38, 3), (52, 34), (60, 56))]
    return (200, 66), defs, out + layers(t, ('#10205a', '#10205a', 9, .8, 1.8), ('#fff', '#fff', 4.4, 0, 0),
                                         ('url(#t)', None, 1, 0, 0))


def ball(ch, c1, c2):
    """煩悩の球。角と、一文字。"""
    defs = ['<radialGradient id="b" cx=".36" cy=".3" r=".8"><stop offset="0" stop-color="#fff"/>'
            f'<stop offset=".3" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></radialGradient>']
    return (48, 48), defs, [path('M10 15L8 2L20 8ZM38 15L40 2L28 8Z', '#ffd45a', '#2b0f45', 1.8),
                            '<circle cx="24" cy="26" r="19.5" fill="url(#b)" stroke="#2b0f45" stroke-width="2.4"/>',
                            *layers(text(ch, 'serif', 900, (13, 15, 22, 22)), ('#fff', '#fff', 3.6, 0, 0), ('#2b0f45', None, 1, 0, 0))]


def flash():
    x, y = 100, 80
    defs = [radial('f', x, y, 80, [(0, '#fff'), (.35, '#fffbd0'), (.7, '#ffe04a', .8), (1, '#ffb52e', 0)])]
    return (200, 160), defs, [f'<circle cx="{x}" cy="{y}" r="80" fill="url(#f)"/>', star(x, y, 78, 30, 14, fill='#fff', opacity=.9)]


PADDLE = (22, 57, 62)               # 左のパドルの軸の位置（100x95 の絵の中）と、長さ
SWING = (22, -5, -32)               # パドルの角度。下、途中、上


def paddle(pose, right=False):
    """球を打ち上げるパドル。右は左の裏返し。"""
    x, y, r = PADDLE
    defs = [linear('p', 0, -10, 0, 10, [(0, '#ff9a7a'), (.4, '#e8203a'), (1, '#8a0a24')]),
            linear('q', 0, -10, 0, 10, [(0, '#fff6cf'), (.5, '#d99a2c'), (1, '#7a4a14')])]
    arm = f'M0 -11L{r - 6} -6.5A6.5 6.5 0 0 1 {r - 6} 6.5L0 11A11 11 0 0 1 0 -11Z'
    g = group([path(arm, '#fff', '#2a0610', 5), path(arm, 'url(#p)', '#ffd76a', 1.8),
               path(f'M8 -5.5L{r - 9} -2.8', stroke='#fff', w=2, opacity=.65),
               '<circle r="6.5" fill="url(#q)" stroke="#2a0610" stroke-width="1.6"/>'],
              transform=f'translate({x} {y}) rotate({SWING[pose]})')
    return (100, 95), defs, [group([g], transform='translate(100 0) scale(-1 1)') if right else g]


# ---- 2231 鐘ASMR（2232 左の耳元の音、2233 右の耳元の音、2234 左右の位置を示すつまみ） ----------------------
PAN = (100, 256, 62)                # つまみの真ん中の位置と、左右に動く幅


def ear(x, y):
    """左耳の形のマイク。"""
    return group([f'<circle r="25" fill="url(#mic)" stroke="#0c0d14" stroke-width="2"/>',
                  path('M7 -17C-5 -24 -17 -15 -15 -2C-14 7 -8 9 -7 16C-5 22 4 21 5 14C6 8 11 5 11 -3C12 -9 11 -14 7 -17Z',
                       'url(#skin)', '#6b3a32', 1.8),
                  path('M5 -12C-3 -17 -11 -11 -9 -2C-8 3 -4 4 -4 9M4 -7C-2 -9 -5 -4 -2 0C1 3 3 1 4 4', stroke='#a8604f', w=1.6)],
                 transform=f'translate({x} {y})')


def asmr():
    """配信の画面。両側に耳の形のマイク、下に左右の位置。"""
    x, y, w = PAN
    defs = [linear('p', 0, 0, 200, 0, [(0, '#3a2350'), (1, '#1a1836')]),
            radial('mic', -6, -8, 34, [(0, '#5a5f74'), (1, '#1c1e2a')]),
            radial('skin', -4, -6, 26, [(0, '#ffe6d8'), (1, '#e8a890')]),
            linear('t', 0, 9, 0, 24, [(0, '#fff'), (1, '#ffb8dc')])]

    def panel(y0, y1):
        return path(f'M10 {y0}H190A7 7 0 0 1 197 {y0 + 7}V{y1 - 7}A7 7 0 0 1 190 {y1}H10A7 7 0 0 1 3 {y1 - 7}V{y0 + 7}'
                    f'A7 7 0 0 1 10 {y0}Z', 'url(#p)', '#ffb8dc', 1.6, fill_opacity=.93)
    out = [panel(4, 46), path(d(text('【鐘ASMR】', 'sans', 900, (12, 9.5, 88, 15))), 'url(#t)'),
           path('M158 10H190V22H158Z', '#e0202c'), label('LIVE', 174, 12, 8, '#fff', 900, width=23, anchor='c'),
           label('耳元でささやく除夜の鐘', 14, 29.5, 11, '#ffe6f4', 700, width=138),
           ear(29, 160), group([ear(29, 160)], transform='translate(200 0) scale(-1 1)'),
           panel(238, 292), path(f'M{x - w} {y}H{x + w}', stroke='#0c0d1c', w=7), path(f'M{x - w} {y}H{x + w}', stroke='#8f86b8', w=3),
           path(f'M{x} {y - 6}V{y + 6}', stroke='#ffe6f4', w=1.4),
           label('左', 13, y - 6, 12, '#ffb8dc', 900, width=12), label('右', 187, y - 6, 12, '#ffb8dc', 900, width=12, anchor='r'),
           label('※イヤホン推奨', 12, 274, 9, '#d8cff0', width=62), label('※左右に振る意味はありません', 188, 274, 9, '#d8cff0', width=108, anchor='r')]
    return (200, 300), defs, out


def whisper(right=False):
    """耳元で鳴る音。波だけを左右で裏返し、文字は裏返さない。"""
    waves = [path(f'M{44 - r} {n(62 - r * .7)}Q{n(44 - r * 1.45)} 62 {44 - r} {n(62 + r * .7)}', stroke=c, w=w)
             for r in (8, 18, 28) for c, w in (('#5a2a6e', 5), ('#ffd0ea', 2.6))]
    t = text('ご〜ん…', 'serif', 900, (8, 10, 74, 22), warp=lambda x, y: (x, y + 2.5 * math.sin(x / 11)))
    body = [group(waves, transform='translate(90 0) scale(-1 1)') if right else group(waves)]
    return (90, 92), [], body + layers(t, ('#5a2a6e', '#5a2a6e', 6.5, .5, 1), ('#fff', None, 1, 0, 0))


def knob():
    return (24, 24), [radial('k', 9, 8, 14, [(0, '#fff'), (.5, '#ff9fd0'), (1, '#c8408c')])], [
        '<circle cx="12" cy="12" r="9" fill="url(#k)" stroke="#3a1030" stroke-width="2"/>']


EFFECTS = {2001: goon, 2011: nirvana, 2021: card, 2031: great, 2041: fatality, 2051: homerun, 2061: combo, 2071: dispel,
           2081: frozen, 2091: loading, 2092: loading_bar, 2101: trophy, 2111: nirvana_end, 2121: miss, 2131: sunrise,
           2141: advert, 2151: exciting, 2152: goal, 2153: shoot, 2154: lambda: ball('煩', '#e08aff', '#7a2ab8'),
           2155: lambda: ball('悩', '#7fd4ff', '#1f5fc0'), 2156: lambda: ball('欲', '#ff9a9a', '#c01f3a'), 2157: flash,
           **{2220 + 3 * s + p: (lambda p=p, s=s: paddle(p, s == 1)) for s in (0, 1) for p in range(3)},
           2231: asmr, 2232: whisper, 2233: lambda: whisper(True), 2234: knob}


def draw(i):
    size, defs, body = EFFECTS[i]()
    return svg(size, defs, body), size
