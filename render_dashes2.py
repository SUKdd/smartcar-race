# -*- coding: utf-8 -*-
"""用更严的浅灰判定重绘避障区虚线，排除白/蓝抗锯齿边缘噪声。"""
from PIL import Image

im = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
PX = im.load()
OFF = 3

# 采样真实虚线颜色
samples = []
for y in range(90, 100):
    for x in range(105, 120):
        samples.append(PX[x - OFF, y - OFF])
samples.sort(key=lambda c: sum(c))
print('sample mid colors:', samples[len(samples) // 2])

X0, X1, Y0, Y1 = 88, 345, 42, 200
W, H = X1 - X0, Y1 - Y0
out = Image.new('RGB', (W * 3, H * 3), (255, 255, 255))
OP = out.load()
for y in range(Y0, Y1):
    for x in range(X0, X1):
        c = PX[x - OFF, y - OFF]
        r, g, b = c
        if r >= 200 and g >= 215 and b >= 215 and max(c) - min(c) <= 30:
            for dy in range(3):
                for dx in range(3):
                    OP[(x - X0) * 3 + dx, (y - Y0) * 3 + dy] = (200, 30, 30)
out.save('z13_dashes.png')
print('saved z13_dashes.png', out.size)
