# -*- coding: utf-8 -*-
"""在 ⑥ 环路区域（x 150..212, y 205..295）寻找黑色中心线像素。"""
from PIL import Image

im = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
PX = im.load()
OFF = 3


def at(x, y):
    return PX[x - OFF, y - OFF]


def is_black(c):
    return c[0] < 105 and c[1] < 105 and c[2] < 105


cnt = 0
for y in range(205, 296):
    row = []
    for x in range(150, 213):
        row.append('K' if is_black(at(x, y)) else '.')
    s = ''.join(row)
    if 'K' in s:
        print('y=%3d: %s' % (y, s))
        cnt += 1
print('rows with black:', cnt)
