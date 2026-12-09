# -*- coding: utf-8 -*-
"""在 ⑤ 左侧（x 95..175, y 90..145）寻找浅灰虚线像素，确认钩子轨迹是否存在。"""
from PIL import Image

im = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
PX = im.load()
OFF = 3


def at(x, y):
    return PX[x - OFF, y - OFF]


# 浅灰判定：RGB 接近且偏亮灰蓝
def is_gray(c):
    r, g, b = c
    mx, mn = max(c), min(c)
    return 150 < r < 245 and mx - mn < 25 and abs(r - g) < 20


print('    x: ' + ''.join(['%d' % (x // 10 % 10) for x in range(95, 176)]))
print('    x: ' + ''.join(['%d' % (x % 10) for x in range(95, 176)]))
for y in range(90, 146):
    row = ''.join('G' if is_gray(at(x, y)) else '.' for x in range(95, 176))
    if 'G' in row:
        print('y=%3d: %s' % (y, row))
