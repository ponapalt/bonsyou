"""昔のシェル（2011 年）の実写の鐘と撞木。着せ替え「昔の鐘」「昔の撞木」のパーツにする。元の絵は photo/ にある。"""
from pathlib import Path

import bell
import rams

SRC = Path(__file__).resolve().parent / 'photo'
BELL = 1109                         # 鐘の番号。bells.py の BELLS の続き
RAM = len(rams.RAMS)                # 撞木の種類の番号。rams.py の RAMS の続き
# 鐘は今の絵より少し小さいので、縦横比を変えずに広げて、下の端（y）と、撞木の当たる左の縁（x）を揃える
SCALE, LEFT, BOTTOM = 1.04, 15, 291


def draw_bell():
    from PIL import Image
    im = Image.open(SRC / 'bell.png').convert('RGBA')
    im = im.crop(im.getchannel('A').getbbox())
    # 透明な画素の色が縁に混ざらないように、アルファを掛けてから広げる
    im = im.convert('RGBa').resize((round(im.width * SCALE), round(im.height * SCALE)), Image.LANCZOS).convert('RGBA')
    out = Image.new('RGBA', bell.SIZE)
    out.paste(im, (LEFT, BOTTOM - im.height))
    return out


def draw_ram(s):
    """縄のコマ s（1000〜1015）に当たる絵。縄も丸太も 1 枚に写っている。大きさは今の撞木と同じ。"""
    from PIL import Image
    return Image.open(SRC / f'ram{s}.png').convert('RGBA')
