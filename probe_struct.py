# -*- coding: utf-8 -*-
"""探查若干关键像素列的颜色分布，厘清顶部车道与环岛回路的衔接。"""
from PIL import Image

im = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
PX = im.load()
OFF = 3


def at(x, y):
    return PX[x - OFF, y - OFF]


def cls(c):
    r, g, b = c
    if r > 230 and g > 230 and b > 230:
        return 'W'   # 道路
    if abs(r - 6) < 40 and abs(g - 113) < 40 and abs(b - 209) < 40:
        return 'B'   # 蓝（场地/岛）
    if r < 105 and g < 105 and b < 105:
        return 'K'   # 黑（中心线/文字）
    if abs(r - 6) < 45 and abs(g - 192) < 45 and abs(b - 209) < 45:
        return 'C'   # 青
    if abs(r - 4) < 45 and abs(g - 55) < 45 and abs(b - 173) < 45:
        return 'D'   # 深蓝（锥桶）
    return '?'


for x in (95, 110, 120, 130, 140, 160, 180):
    s = []
    for y in range(125, 235):
        s.append(cls(at(x, y)))
    print('x=%3d y125-234: %s' % (x, ''.join(s)))
print()
for x in (95, 110, 120, 130, 140):
    s = []
    for y in range(280, 360):
        s.append(cls(at(x, y)))
    print('x=%3d y280-359: %s' % (x, ''.join(s)))
