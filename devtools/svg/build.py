"""シェル master の画像と surfaces.txt、.ukagaka/preview の複製、thumbnail.png を作る。

使い方: python devtools/svg/build.py
"""
import functools
import math
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import bell
import bells
import effects
import photo
import rams
from pen import path, render, svg

ROOT = Path(__file__).resolve().parents[2]
SHELL = ROOT / 'shell/master'
OUT = Path(__file__).resolve().parent / 'out'

# エフェクトの番号: (重ねる高さ、出方、消えるときに 1 コマで動く縦の量、くじの本数)
FX = {
    2001: (20, 'pop', 4, 7),        # ごーん゛（ふつう）
    2011: (20, 'pop', 4, 1),        # 涅槃状態!!
    2021: (0, 'fade', 0, 1),        # SSR のカード枠
    2031: (220, 'pop', -4, 1),      # GREAT
    2041: (185, 'pop', -4, 1),      # FATALITY
    2051: (50, 'pop', -4, 1),       # ホームラン
    2061: (50, 'pop', -4, 1),       # フルコンボ!!
    2071: (20, 'pop', 4, 1),        # 108煩悩退散!
    2081: (70, 'pop', 0, 1),        # 煩悩.exe は応答していません
    2091: (110, 'load', 0, 1),      # 来年を読み込んでいます… 99%
    2101: (4, 'slide', 0, 1),       # 実績を解除しました
    2111: (100, 'slow', 0, 1),      # 成仏しました
    2121: (90, 'drop', 14, 1),      # MISS
    2131: (75, 'pop', 0, 1),        # フライングの初日の出
    2141: (90, 'pop', 0, 1),        # 広告
    2151: (0, 'shoot', 0, 1),       # 108の煩悩を鐘のゴールにシュゥゥゥーッ!! 超!エキサイティン!!
    2231: (0, 'asmr', 0, 0),        # 鐘ASMR。音も左右に振るので、くじは辞書が引く（EffectAnimation）
}
POP = ((5, 55), (6, 85))            # 番号に足す数と、縮める割合（%）。飛び出してくるときのコマ
BAR = ((3, 0), (4, 22), (5, 78), (6, 100))      # 読み込みのバーが伸びるコマ（2094 は空、2097 で 99%）


# 薄れて消えるのではない退場。('move', [(dx, dy)...]) は動いて画像の外へ、('scale', [(横%, 縦%)...]) は縮んで消える
def _run(dx, dy, n=8, back=0.0):
    """だんだん速くなる動き。back は、走り出す前に反対へ引く割合。"""
    ts = [k / n for k in range(1, n + 1)]
    return [(round(dx * (t * t * (1 + back) - back * t)), round(dy * (t * t * (1 + back) - back * t))) for t in ts]


EXIT = {
    2021: ('scale', [(82, 100), (55, 100), (26, 100), (6, 100)]),       # カードが裏返るように閉じる
    2051: ('move', _run(190, -118)),                                    # 右上へ場外ホームラン
    2071: ('move', _run(-196, 0, back=.35)),                            # 少しためて、左へ退散
    2081: ('scale', [(92, 92), (76, 76), (52, 52), (24, 24)]),          # ウインドウが閉じる
    2101: ('move', _run(0, -54, 5)),                                    # 通知が上へ引っ込む
    2121: ('move', _run(0, 206)),                                       # 下へ落ちる
    2131: ('move', _run(0, 222, back=.12)),                             # 出直す（日が沈む）
    2141: ('scale', [(100, 70), (100, 38), (100, 12), (100, 3)]),       # 広告の枠がたたまれる
}
CANVAS = bell.SIZE
SWING = list(rams.SWING)          # 撞木のコマ。先頭が静止
BODY = 15                         # 撞くものの絵の番号（1200 + 20 * 種類 + BODY）
FLAME = {1114: 1, 1124: 2}        # 道成寺（1104）の、炎の揺れのコマ


def leaving(i):
    """退場のコマ。(番号, x, y, element の行)。画像の外に出るところは --clipping で切り、余白を増やさない。"""
    if i not in EXIT:
        return []
    kind, steps = EXIT[i]
    (w, h), y0, out = effects.EFFECTS[i]()[0], FX[i][0], []
    for dx, dy in steps:
        n = i + 1000 + len(out)
        if kind == 'scale':
            opt = f'--scaling,{dx}%,{dy}%'
            x, y = round(w * (100 - dx) / 200), y0 + round(h * (100 - dy) / 200)
        else:
            left, top = max(0, -dx), max(0, -(y0 + dy))
            right, bottom = min(w, CANVAS[0] - dx), min(h, CANVAS[1] - y0 - dy)
            if right <= left or bottom <= top:
                break
            opt, x, y = f'--clipping,{left},{top},{right},{bottom}', max(0, dx), max(0, y0 + dy)
        out.append((n, x, y, f'element0,overlay,surface{i}.png,0,0,{opt}'))
    return out


def shake():
    """鐘の震え（animation200）。余韻に合わせて、22 秒かけて振れ幅が細っていく。"""
    out, wait, last = [(100, 0)], 0, 100
    for i in range(1, 1101):
        wait += 20
        v = 100 + round(5.2 * math.exp(-i / 420) * math.sin(2 * math.pi * i / 18))
        if v != last or i == 1100:
            out.append((100 if i == 1100 else v, wait))
            wait, last = 0, v
    return [f'animation200.pattern{k},scaling,0,{w},{v},100' for k, (v, w) in enumerate(out)]


def _put(i, x, y, r=100):
    """画像 i を、真ん中が (x, y) になるように r% で重ねる。画像の外（負の座標）に出ない範囲で使う。"""
    w, h = effects.EFFECTS[i]()[0]
    left, top = max(0, round(x - w * r / 200)), max(0, round(y - h * r / 200))
    return f'overlay,surface{i}.png,{left},{top}' + (f',--scaling,{r}%,{r}%' if r != 100 else '')


def _toward(cx, cy, r):
    """(cx, cy) が真ん中の絵を、穴を中心に r% へ縮めたときの、真ん中の位置。"""
    gx, gy = effects.GOAL
    return gx + (cx - gx) * r / 100, gy + (cy - gy) * r / 100


@functools.lru_cache(None)
def shoot():
    """煩悩シュートのコマ（2160 以降）。[(番号, 待ち, element の行)]。待ちは、そのコマが出るまでの時間。

    穴が開く → 左右から転がってくる煩悩の球を、2 本のパドルが交互に穴へ叩き込む（最後は同時） → 光る → 決め台詞 → 台詞も穴も、鐘の中へ吸い込まれる。
    """
    gx, gy = effects.GOAL
    out = []

    def add(wait, *els):
        out.append((2160 + len(out), wait, [f'element{k},{e}' for k, e in enumerate(els)]))

    def hole(r=100):
        return _put(2152, *_toward(100, 150, r), r)
    def paddles(left, right, r=100):
        return [_put(2220 + 3 * s + p, *_toward(50 + 100 * s, 252.5, r), r) for s, p in enumerate((left, right))]
    for r, t in ((25, 0), (65, 40), (100, 40)):
        add(t, hole(r), *paddles(0, 0, r))
    # 打つコマと、打つ側（0 が左、1 が右）。同じ側は 6 コマおき
    hits = [(5 + 3 * k, k % 2) for k in range(10)] + [(35, 0), (35, 1)]
    roll, flight = 5, 5                                 # 転がってくるコマ数と、穴に届くまでのコマ数
    for f in range(hits[-1][0] + flight):
        pose, balls, sparks = [0, 0], [], []
        for k, (h, side) in enumerate(hits):
            pose[side] = {-1: 1, 0: 2, 1: 1}.get(f - h, pose[side])
            for m in range(3):
                cx, cy = 45 + 17 * m, 246 + 6 * m       # パドルに載ったところ
                if h - roll <= f < h:
                    t = (f - h + roll) / (roll - 1)
                    y0 = 156 + 25 * m
                    x, y, size = 26 + (cx - 26) * t, y0 + (cy - y0) * t * t, round(100 - 25 * t)
                elif h <= f < h + flight:
                    t = (f - h + 1) / flight
                    x = cx + (gx - cx) * t + (m - 1) * 14 * math.sin(math.pi * t)
                    y, size = cy + (gy - cy) * t, round(75 - 57 * t)
                else:
                    continue
                balls.append((size, _put(2154 + (k + m) % 3, 200 - x if side else x, y, size)))
            if f == h:
                sparks.append(_put(2157, 138 if side else 62, 244, 36))
        balls.sort(key=lambda v: v[0])                  # 手前の（大きい）球ほど上に重ねる
        up = f - hits[0][0]
        shout = [_put(2153, 100, 86 - f % 2 * 3, min(100, 64 + up * 9))] if up >= 0 else []
        add(500 if f == 0 else 45, hole(), *paddles(*pose), *sparks, *(v for _, v in balls), *shout)
    for r in (45, 100):
        add(45, hole(), *paddles(2, 2), _put(2157, gx, gy, r))
    for r, t in ((50, 40), (80, 40), (100, 40)):
        add(t, hole(), *paddles(2, 2), _put(2151, 100, 122, r))
    for r in (75, 45, 20, 6):
        add(2200 if r == 75 else 40, hole(r), *paddles(2, 2, r), _put(2151, *_toward(100, 122, r), r))
    return out


# 鐘の音を左右に振る (時刻 ms, 左右 -90〜90)。yaya_all.txt の AsmrPan と同じにする
PAN = ((800, 0), (1400, -90), (2400, -90), (3400, 90), (4800, 90), (5600, -90), (6800, -90), (7300, 90), (7900, -90), (8500, 90),
       (9500, 0))
ASMR = 2246                         # 左右が真ん中のコマ。15 ごとに 1 つずつ、2240（左）〜2252（右）


def asmr():
    """鐘ASMR のコマ。[(番号, element の行)]。2253 と 2254 は、左右に寄りきったときの、音の波が揺れるコマ。"""
    x, y, w = effects.PAN

    def pose(b, wave):
        els = [_put(2231, 100, 150), _put(2234, x + w * b / 90, y)]
        if abs(b) >= 60:
            els.append(_put(2233 if b > 0 else 2232, 145 if b > 0 else 55, 100, wave))
        return [f'element{k},{e}' for k, e in enumerate(els)]
    return [(ASMR + k, pose(15 * k, 100)) for k in range(-6, 7)] + [(2253, pose(-90, 90)), (2254, pose(90, 90))]


def asmr_seq():
    """[(時刻, 番号, 不透明度)]。"""
    seq = [(60 * k, ASMR, a) for k, a in enumerate((50, 110, 180, 255))]
    for t in range(PAN[0][0], PAN[-1][0] + 1, 100):
        (t0, b0), (t1, b1) = next((p, q) for p, q in zip(PAN, PAN[1:]) if p[0] <= t <= q[0])
        b = b0 + (b1 - b0) * (t - t0) / (t1 - t0)
        s = ASMR + math.floor(b / 15 + .5)
        if abs(b) == 90 and t // 200 % 2:
            s = 2254 if b > 0 else 2253
        if s != seq[-1][1]:
            seq.append((t, s, 255))
    return seq + [(10500 + 80 * k, ASMR, a) for k, a in enumerate((200, 140, 80, 30))]


def effect(i):
    """エフェクト 1 つ分のコマ。(番号, 待ち, x, y, 不透明度)"""
    y, kind, move, _ = FX[i]
    w, h = effects.EFFECTS[i]()[0]
    if kind == 'shoot':
        f = [f'animation{i}.pattern{k},overlay,{s},{t},0,0' for k, (s, t, _) in enumerate(shoot())]
        return [f'animation{i}.interval,none', *f, f'animation{i}.pattern{len(f)},overlay,-1,40,0,0']
    if kind == 'asmr':
        out, last = [f'animation{i}.interval,none'], 0
        for k, (t, s, a) in enumerate(asmr_seq()):
            out.append(f'animation{i}.pattern{k},overlay,{s},{t - last},0,0' + (f',--alpha,{a}' if a < 255 else ''))
            last = t
        return out + [f'animation{i}.pattern{len(out) - 1},overlay,-1,80,0,0']
    show, hold, wait = i, 2000, 60
    if kind == 'pop':
        f = [(i + k, 0 if n == 0 else 40, 0, y, 255) for n, (k, _) in enumerate(POP)] + [(i, 40, 0, y, 255)]
    elif kind == 'load':
        show, hold = i + 6, 2400
        f = [(i + k, t, 0, y, 255) for (k, _), t in zip(BAR, (0, 250, 350, 250))]
    elif kind == 'slide':
        f = [(i, 0 if n == 0 else 40, 0, y + d, a) for n, (d, a) in enumerate(((24, 60), (14, 130), (6, 200), (0, 255)))]
    elif kind == 'drop':
        f = [(i, 0 if n == 0 else 40, 0, y + d, 255) for n, d in enumerate((-40, -28, -10, 0, -6, 0))]
        hold = 1400
    else:
        slow = kind == 'slow'
        f = [(i, 0 if a == 40 else 90 if slow else 40, 0, y, a) for a in (40, 85, 130, 175, 215, 255)]
    if kind == 'load':                  # 99% まで来て、振り出しに戻る
        f.append((i + 3, hold, 0, y, 255))
        show, hold = i + 3, 900
    bye = leaving(i)
    wait = 30 if bye else wait
    f += [(n, hold if k == 0 else wait, x, yy, 255) for k, (n, x, yy, _) in enumerate(bye)]
    for n, a in enumerate(() if bye else (210, 165, 120, 80, 40), 1):
        f.append((show, hold if n == 1 else wait, 0, y + move * n, a))
    out = [f'animation{i}.interval,none']
    for k, (s, t, x, yy, a) in enumerate(f):
        out.append(f'animation{i}.pattern{k},overlay,{s},{t},{x},{yy}' + (f',--alpha,{a}' if a < 255 else ''))
    return out + [f'animation{i}.pattern{len(f)},overlay,-1,{wait},0,0']


def parts(i):
    """1 枚の絵から、定義だけで作るコマ（縮めた絵、伸びるバー）。"""
    kind, (w, h) = FX[i][1], effects.EFFECTS[i]()[0]
    out = []
    if kind == 'pop':
        for k, r in POP:
            x, y = round(w * (100 - r) / 200), round(h * (100 - r) / 200)
            out.append((i + k, [f'element0,overlay,surface{i}.png,{x},{y},--scaling,{r}%,{r}%']))
    elif kind == 'load':
        x, _, bw, _ = effects.BAR
        for k, r in BAR:
            e = [f'element0,overlay,surface{i}.png,0,0']
            if r == 100:
                e.append(f'element1,overlay,surface{i + 1}.png,0,0')
            elif r:
                # 「99%」の字に掛からないように、バーの高さだけを切り抜く
                e.append(f'element1,overlay,surface{i + 1}.png,0,0,--clipping,0,0,{x + round(bw * r / 100)},51')
            out.append((i + k, e))
    elif kind == 'shoot':
        out += [(s, e) for s, _, e in shoot()]
    elif kind == 'asmr':
        out += asmr()
    return out + [(n, [e]) for n, _, _, e in leaving(i)]


def dressup():
    """着せ替え「鐘」（animation30 から）。名前は descript.txt に書く。surface0 は透明。"""
    out = []
    for k, i in enumerate((*bells.BELLS, photo.BELL)):
        out += [f'animation{30 + k}.interval,bind', f'animation{30 + k}.pattern0,add,{i},0,0,0', '']
    # 道成寺の炎。descript.txt の addid で 34 と一緒に着く。34 が常に敷いてあるので、コマの切れ目でも鐘は消えない
    out.append('animation134.interval,bind+always')
    out += [f'animation134.pattern{m},overlay,{f},130,0,0' for m, f in enumerate((*FLAME, 1104))]
    return out + ['']


def ram(k, s):
    """撞木 k 種めの、縄のコマ s（1000〜1015）に当たるサーフェスの番号。"""
    return 1200 + 20 * k + SWING.index(s)


def ram_parts():
    """縄の絵と、撞くものの絵を重ねたコマ。"""
    x, y = rams.VIEW[:2]
    return [(ram(k, s), [f'element0,overlay,surface{s}.png,0,0',
                         f'element1,overlay,surface{1200 + 20 * k + BODY}.png,{x + dx},{y - rams.lift(dx)}'])
            for k in range(len(rams.RAMS)) for s, dx in rams.SWING.items()]


def ram_dressup():
    """着せ替え「撞木」（animation40 から）と、それぞれの撞く動き（animation100 から。辞書が選んで再生する）。"""
    seq = [(1001, 0), (1002, 30), (1003, 30), (1004, 30), (1005, 30), (1004, 200), (1003, 10), (1002, 10), (1001, 10),
           (1000, 10), (1011, 10), (1012, 10), (1013, 10), (1014, 10), (1015, 10), (1014, 500), (1013, 50), (1012, 50),
           (1011, 50), (1000, 50)]
    out, kinds = [], (*range(len(rams.RAMS)), photo.RAM)
    for k in kinds:
        out += [f'animation{40 + k}.interval,bind', f'animation{40 + k}.pattern0,add,{ram(k, 1000)},0,0,0', '']
    for k in kinds:
        # replace は透明なところも上書きするので、下に敷いた静止の絵が透けない
        out.append(f'animation{100 + k}.interval,none')
        out += [f'animation{100 + k}.pattern{m},replace,{ram(k, s)},{t},0,0' for m, (s, t) in enumerate(seq)]
        out += [f'animation{100 + k}.pattern{len(seq)},replace,-1,10,0,0', '']
    return out


def surfaces():
    lots = '.'.join(str(i) for i, v in FX.items() for _ in range(v[3]))
    s0 = dressup() + ['animation2000.interval,none', f'animation2000.pattern0,start,[{lots}]', '']
    for i in FX:
        s0 += effect(i) + ['']
    s0 += ['animation200.interval,none'] + shake()
    out = ['charset,UTF-8', '', '// devtools/svg/build.py が書き出す。手で直さない', '', 'descript', '{', 'version,1', '}', '']
    for i, body in [(0, s0), (10, ram_dressup())] + ram_parts() + [p for i in FX for p in parts(i)]:
        out += [f'surface{i}', '{', *body, '}', '']
    return '\n'.join(out)


def standing():
    """いつもの撞木の静止した絵（プレビューなどの素材用）。"""
    from PIL import Image
    im = Image.open(SHELL / 'surface1000.png').convert('RGBA')
    im.alpha_composite(Image.open(SHELL / f'surface{1200 + BODY}.png').convert('RGBA'), rams.VIEW[:2])
    return im


def thumbnail():
    """夜の鐘楼。鐘と撞木の絵を並べて縮める。"""
    from PIL import Image
    w, h = 120, 113
    im = Image.open(OUT / 'night.png').convert('RGBA')
    b = Image.open(SHELL / 'surface1100.png').convert('RGBA')
    g = standing()
    pic = Image.new('RGBA', (460, 300))
    pic.alpha_composite(b, (230, 0))
    pic.alpha_composite(g, (0, 0))
    pic = pic.crop((120, 0, 430, 292)).convert('RGBa').resize((116, 109), Image.LANCZOS).convert('RGBA')
    im.alpha_composite(pic, (2, 2))
    im.crop((0, 0, w, h)).convert('RGB').save(ROOT / 'thumbnail.png', optimize=True)


def night():
    stars = ''.join(f'<circle cx="{(i * 47) % 118 + 1}" cy="{(i * 29) % 80 + 2}" r="{.5 + i % 3 * .25}" fill="#fff" '
                    f'opacity="{.4 + i % 4 * .15}"/>' for i in range(26))
    return svg((120, 113), ['<linearGradient id="n" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1433"/>'
                            '<stop offset="1" stop-color="#4a4f86"/></linearGradient>'],
               ['<rect width="120" height="113" fill="url(#n)"/>', stars, '<circle cx="24" cy="22" r="11" fill="#fff3c4"/>',
                path('M0 113V101C30 96 80 96 120 101V113Z', '#e9eefb')])


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    from PIL import Image
    for size, i in ((bell.SIZE, '0000'), (rams.SIZE, '0010')):
        Image.new('RGBA', size).save(SHELL / f'surface{i}.png', optimize=True)
    jobs = [(f(), bell.SIZE, f'surface{i}') for i, (_, f) in bells.BELLS.items()]
    jobs += [(bells.dojoji(k), bell.SIZE, f'surface{i}') for i, k in FLAME.items()]
    jobs += [(rams.ropes(dx), rams.SIZE, f'surface{i}') for i, dx in rams.SWING.items()]
    jobs += [(rams.draw(k), rams.VIEW[2:], f'surface{1200 + 20 * k + BODY}') for k in range(len(rams.RAMS))]
    jobs += [(*effects.draw(i), f'surface{i}') for i in effects.EFFECTS]
    for s, _, name in jobs:
        (OUT / f'{name}.svg').write_text(s, encoding='utf-8', newline='\n')
    render([(s, size, SHELL / f'{name}.png') for s, size, name in jobs] + [(night(), (120, 113), OUT / 'night.png')])
    photo.draw_bell().save(SHELL / f'surface{photo.BELL}.png', optimize=True)
    for s in SWING:
        photo.draw_ram(s).save(SHELL / f'surface{ram(photo.RAM, s)}.png', optimize=True)
    (SHELL / 'surfaces.txt').write_text(surfaces(), encoding='utf-8', newline='\n')
    shutil.copyfile(SHELL / 'surface1100.png', ROOT / '.ukagaka/preview/sakura.png')
    standing().save(ROOT / '.ukagaka/preview/kero.png', optimize=True)
    thumbnail()
    (OUT / 'night.png').unlink()
