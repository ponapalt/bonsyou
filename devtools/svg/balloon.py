"""専用バルーン balloon/bonsyou の画像を作る。descript.txt と balloon*s.txt は手で書く（balloonk2s.txt は balloonk0s.txt の写し）。

使い方: python devtools/svg/balloon.py
"""
import math
import shutil
import sys
from pathlib import Path

sys.dont_write_bytecode = True
from pen import d, group, linear, n, path, radial, render, svg, text

ROOT = Path(__file__).resolve().parents[2]
DIR = ROOT / 'balloon/bonsyou'
OUT = Path(__file__).resolve().parent / 'out'

W, BODY, TALL, TAIL = 200, 206, 461, 9      # 鐘と同じ幅。本体の高さは 0 番と 2 番。しっぽは下端の中央
BOX = 280                           # 入力ボックスの幅

BRONZE = dict(top='#f7faf3', bottom='#dde8db', edge='#1f4a41', line='#7fa492', mark='#2f6a5b')
WOOD = dict(top='#fdf7ea', bottom='#f0e0c2', edge='#6b3f1d', line='#c49a5a', mark='#8a5a2a')


def frame(w, h, r=10, tail=False, i=1.0):
    """角の丸い枠。i は外からの距離。tail なら下端の中央にしっぽを出す。"""
    a, b, c, r = i, w - i, h - i, max(r - i, 1)
    s = f'M{n(a + r)} {n(a)}H{n(b - r)}A{n(r)} {n(r)} 0 0 1 {n(b)} {n(a + r)}V{n(c - r)}A{n(r)} {n(r)} 0 0 1 {n(b - r)} {n(c)}'
    if tail:
        x, y = w / 2, c + TAIL - .5
        s += f'H{n(x + 11)}C{n(x + 4)} {n(c + 1.5)} {n(x + 1)} {n(y - 3)} {n(x)} {n(y)}C{n(x - 1)} {n(y - 3)} {n(x - 4)} {n(c + 1.5)} {n(x - 11)} {n(c)}'
    return s + f'H{n(a + r)}A{n(r)} {n(r)} 0 0 1 {n(a)} {n(c - r)}V{n(a + r)}A{n(r)} {n(r)} 0 0 1 {n(a + r)} {n(a)}Z'


def paper(c, h):
    return [linear('p', 0, 0, 0, h, [(0, c['top']), (1, c['bottom'])]),
            radial('nyu', 0, 0, 1, [(0, '#e2f1e2'), (.45, '#6f9c89'), (1, '#1f4a41')])]


def studs(w, h):
    """四隅の乳（鐘の上のほうにある、ぽちぽち）。"""
    out = []
    for sx, x in ((1, 0), (-1, w)):
        for sy, y in ((1, 0), (-1, h)):
            out += [f'<circle cx="0" cy="0" r="1" fill="url(#nyu)" transform="translate({x + sx * p} {y + sy * q}) scale(2.1)"/>'
                    for p, q in ((6.5, 6.5), (12.5, 6.5), (6.5, 12.5))]
    return out


def lotus(x, y, r):
    """撞座（撞木の当たる、蓮の花の模様）。"""
    petal = f'M0 {n(-r * .36)}C{n(r * .3)} {n(-r * .55)} {n(r * .24)} {n(-r * .82)} 0 {n(-r * .96)}C{n(-r * .24)} {n(-r * .82)} {n(-r * .3)} {n(-r * .55)} 0 {n(-r * .36)}Z'
    out = [path(petal, stroke=BRONZE['mark'], w=1.6, transform=f'rotate({k * 45})') for k in range(8)]
    out += [f'<circle r="{n(r * q)}" fill="none" stroke="{BRONZE["mark"]}" stroke-width="1.6"/>' for q in (.3, 1.06)]
    out += [f'<circle cx="{n(r * .16 * math.cos(t))}" cy="{n(r * .16 * math.sin(t))}" r="1.8" fill="{BRONZE["mark"]}"/>'
            for t in (k * math.tau / 6 for k in range(6))]
    return group(out, transform=f'translate({x} {y})', opacity='.13')


def rings(x, y, r):
    """丸太の木口の年輪。"""
    out = []
    for k, q in enumerate((.1, .24, .4, .56, .7, .82, 1)):
        pts = [(r * q * (1 + .035 * math.sin(3 * t + k * .5)) * math.cos(t) - r * .08 * (1 - q),
                r * q * (1 + .035 * math.sin(3 * t + k * .5)) * math.sin(t)) for t in (j * math.tau / 60 for j in range(60))]
        out.append(path(d([pts]), stroke=WOOD['mark'], w=3 if q == 1 else 1.5))
    out.append(path(f'M{n(r * .1)} 0L{n(r * .78)} {n(-r * .3)}', stroke=WOOD['mark'], w=1.4))
    return group(out, transform=f'translate({x} {y})', opacity='.14')


def sakura(h=BODY):
    c = BRONZE
    return svg((W, h + TAIL), paper(c, h), [
        path(frame(W, h, tail=True), 'url(#p)', c['edge'], 2), lotus(150, h - 64, 38),
        path(frame(W, h, i=3.5), stroke=c['line'], w=.9), *studs(W, h)])


def kero(h=BODY):
    """縁は、撞木を吊る縄。"""
    c = WOOD
    f = frame(W, h, tail=True, i=2)
    return svg((W, h + TAIL), paper(c, h), [
        path(f, 'url(#p)', c['edge'], 4), path(f, stroke='#dcb878', w=2.6),
        f'<path d="{f}" fill="none" stroke="{c["edge"]}" stroke-width="2.6" stroke-dasharray="1 3.4" opacity=".75"/>',
        rings(150, h - 64, 38), path(frame(W, h, i=6), stroke=c['line'], w=.8, opacity='.7')])


def box(caption, h):
    c = BRONZE
    return svg((BOX, h), paper(c, h), [
        path(frame(BOX, h, 8), 'url(#p)', c['edge'], 2), path(frame(BOX, h, 8, i=3.5), stroke=c['line'], w=.9),
        path(d(text(caption, 'serif', 700, (10, 6, 11.5 * len(caption), 10), .06)), c['edge'])])


def arrow(up, c):
    return svg((8, 8), [], [path('M4 1L7.3 6.6H.7Z' if up else 'M4 7L.7 1.4H7.3Z', c['mark'], c['edge'], .8)])


# 小さな鐘（10x10）。選択肢の印と、通信中の表示に使う
BELL = 'M5 .8C5.9 .8 6.3 1.4 6.2 2.1C7.7 2.6 8.1 4.2 8.3 7.4L9 8.6V9.2H1V8.6L1.7 7.4C1.9 4.2 2.3 2.6 3.8 2.1C3.7 1.4 4.1 .8 5 .8Z'


def small_bell():
    return svg((10, 10), [], [path(BELL, BRONZE['mark'], BRONZE['edge'], .5), path('M2 6.2H8', stroke='#cfe3d2', w=.7)])


def small_log():
    return svg((10, 10), [], ['<circle cx="5" cy="5" r="4" fill="#e6c48c" stroke="#6b3f1d" stroke-width="1"/>',
                              '<circle cx="5" cy="5" r="1.8" fill="none" stroke="#8a5a2a" stroke-width=".8"/>'])


def online(k):
    """鐘の音が k 本ひろがる。"""
    waves = [path(f'M{n(12 + 5 * j)} {n(4.5 - j)}Q{n(15 + 5.6 * j)} 7 {n(12 + 5 * j)} {n(9.5 + j)}', stroke='#b0602a', w=1.3)
             for j in range(k)]
    return svg((30, 14), [], [group([path(BELL, BRONZE['mark'], BRONZE['edge'], .5)], transform='translate(0 2)'), *waves])


def thumbnail():
    s = sakura().replace('</svg>', path(d(text('梵鐘', 'serif', 700, (52, 72, 96, 46), .08)), BRONZE['edge']) + '</svg>')
    return s


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    DIR.mkdir(parents=True, exist_ok=True)
    jobs = [(f(h), (W, h + TAIL), f'balloon{s}{k}') for s, f in (('s', sakura), ('k', kero)) for k, h in ((0, BODY), (2, TALL))]
    jobs += [(thumbnail(), (W, BODY + TAIL), 'thumbnail')]
    jobs += [(box(s, 48), (BOX, 48), f'balloonc{k}') for k, s in enumerate(('送る', '話す', '教える', '入力', '宛先'))]
    jobs += [(box('文', 200), (BOX, 200), 'balloonc5')]
    for name, c in (('arrow', BRONZE), ('arrowk', WOOD)):
        jobs += [(arrow(k == 0, c), (8, 8), f'{name}{k}') for k in (0, 1)]
    jobs += [(small_bell(), (10, 10), 'marker'), (small_log(), (10, 10), 'markerk'), (small_bell(), (10, 10), 'sstp')]
    jobs += [(online(k), (30, 14), f'online{k}') for k in range(4)]
    for s, _, name in jobs:
        (OUT / f'balloon_{name}.svg').write_text(s, encoding='utf-8', newline='\n')
    render([(s, size, DIR / f'{name}.png') for s, size, name in jobs])
    # 撞木の色は 0 番と 2 番で同じ
    shutil.copyfile(DIR / 'balloonk0s.txt', DIR / 'balloonk2s.txt')
    # 角が透明なので、左上の色で抜かれない .pnr にする
    (DIR / 'thumbnail.png').replace(DIR / 'thumbnail.pnr')
