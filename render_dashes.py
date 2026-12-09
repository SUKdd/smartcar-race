# -*- coding: utf-8 -*-
"""把避障区浅灰像素渲染成二值图，直观确认虚线轨迹形状。"""
from PIL import Image

im = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
PX = im.load()
OFF = 3

X0, X1, Y0, Y1 = 88, 345, 42, 200
W, H = X1 - X0, Y1 - Y0
out = Image.new('RGB', (W * 3, H * 3), (255, 255, 255))
OP = out.load()
for y in range(Y0, Y1):
    for x in range(X0, X1):
        c = PX[x - OFF, y - OFF]
        r, g, b = c
        mx, mn = max(c), min(c)
        if 150 < r < 245 and mx - mn < 25 and abs(r - g) < 20:
            for dy in range(3):
                for dx in range(3):
                    OP[(x - X0) * 3 + dx, (y - Y0) * 3 + dy] = (200, 30, 30)
out.save('z11_dashes.png')
print('saved z11_dashes.png', out.size)
