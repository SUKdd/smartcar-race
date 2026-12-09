# -*- coding: utf-8 -*-
"""绘制避障区全部浅灰像素的 ASCII 图（x 90..345, y 45..145）。"""
from PIL import Image

im = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
PX = im.load()
OFF = 3


def at(x, y):
    return PX[x - OFF, y - OFF]


def is_gray(c):
    r, g, b = c
    mx, mn = max(c), min(c)
    return 150 < r < 245 and mx - mn < 25 and abs(r - g) < 20


X0, X1, Y0, Y1 = 90, 346, 45, 146
hdr1 = ''.join(['%d' % (x // 10 % 10) for x in range(X0, X1)])
hdr2 = ''.join(['%d' % (x % 10) for x in range(X0, X1)])
print('     ' + hdr1)
print('     ' + hdr2)
for y in range(Y0, Y1):
    row = ''.join('G' if is_gray(at(x, y)) else '.' for x in range(X0, X1))
    print('y=%3d %s' % (y, row))
