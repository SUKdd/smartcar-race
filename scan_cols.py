# -*- coding: utf-8 -*-
"""扫描原图，输出若干列的白色（道路）区段，厘清道路拓扑。"""
from PIL import Image

im = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
PX = im.load()
OFF = 3


def at(x, y):
    return PX[x - OFF, y - OFF]


def is_white(c):
    return c[0] > 230 and c[1] > 230 and c[2] > 230


def segs(x, y0=30, y1=510):
    out = []
    st = None
    for y in range(y0, y1):
        if is_white(at(x, y)):
            if st is None:
                st = y
        else:
            if st is not None:
                out.append((st, y - 1)); st = None
    if st is not None:
        out.append((st, y1 - 1))
    return out


for x in (40, 60, 75, 90, 120, 160, 200, 240, 280, 320, 360, 410, 425, 440, 450):
    print('x=%3d: %s' % (x, segs(x)))
