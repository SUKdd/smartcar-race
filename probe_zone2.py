# -*- coding: utf-8 -*-
"""提取避障区虚线轨迹的所有浅灰像素团，按团输出坐标与中心。"""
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


pts = set()
for y in range(40, 200):
    for x in range(90, 345):
        if is_gray(at(x, y)):
            pts.add((x, y))

seen = set()
clusters = []
for p in sorted(pts):
    if p in seen:
        continue
    stack = [p]; seen.add(p); cl = []
    while stack:
        q = stack.pop(); cl.append(q)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                r = (q[0] + dx, q[1] + dy)
                if r in pts and r not in seen:
                    seen.add(r); stack.append(r)
    clusters.append(cl)

# 只保留较大的团（真正的虚线段）
big = [cl for cl in clusters if len(cl) >= 4]
big.sort(key=lambda cl: (sum(p[1] for p in cl) / len(cl), sum(p[0] for p in cl) / len(cl)))
print('dash clusters (n>=4):', len(big))
for cl in big:
    cx = sum(p[0] for p in cl) / len(cl)
    cy = sum(p[1] for p in cl) / len(cl)
    xs = [p[0] for p in cl]; ys = [p[1] for p in cl]
    print('  n=%2d center=(%6.1f,%6.1f)  x[%d,%d] y[%d,%d]' % (len(cl), cx, cy, min(xs), max(xs), min(ys), max(ys)))
