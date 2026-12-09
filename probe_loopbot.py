# -*- coding: utf-8 -*-
"""细查环路下端与主路右缘的衔接（x 75..150, y 325..355）。"""
from PIL import Image

im = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
PX = im.load()
OFF = 3


def at(x, y):
    return PX[x - OFF, y - OFF]


def cls(c):
    r, g, b = c
    if r > 230 and g > 230 and b > 230:
        return 'W'
    if abs(r - 6) < 40 and abs(g - 113) < 40 and abs(b - 209) < 40:
        return 'B'
    if r < 105 and g < 105 and b < 105:
        return 'K'
    return '?'


print('    x: ' + ''.join(['%d' % (x // 10 % 10) for x in range(75, 151)]))
print('    x: ' + ''.join(['%d' % (x % 10) for x in range(75, 151)]))
for y in range(325, 356):
    print('y=%3d: %s' % (y, ''.join(cls(at(x, y)) for x in range(75, 151))))
