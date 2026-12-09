# -*- coding: utf-8 -*-
"""细扫 ⑥ 区域各行白色区段，确认环路与主路的衔接口。"""
from PIL import Image

im = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
PX = im.load()
OFF = 3


def at(x, y):
    return PX[x - OFF, y - OFF]


def is_white(c):
    return c[0] > 230 and c[1] > 230 and c[2] > 230


def segs(y, x0=20, x1=230):
    out = []
    st = None
    for x in range(x0, x1):
        if is_white(at(x, y)):
            if st is None:
                st = x
        else:
            if st is not None:
                out.append((st, x - 1)); st = None
    if st is not None:
        out.append((st, x1 - 1))
    return out


print('--- 上部衔接 y185..235 ---')
for y in range(185, 236, 5):
    print('y=%3d: %s' % (y, segs(y)))
print('--- 下部衔接 y285..345 ---')
for y in range(285, 346, 5):
    print('y=%3d: %s' % (y, segs(y)))
