# -*- coding: utf-8 -*-
"""扩大扫描：x 95..200, y 90..215，找出所有浅灰像素团（聚类）。"""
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


pts = []
for y in range(90, 216):
    for x in range(95, 200):
        if is_gray(at(x, y)):
            pts.append((x, y))
print('gray px count:', len(pts))

# 简单聚类：8 邻域连通
pts_set = set(pts)
seen = set()
clusters = []
for p in pts:
    if p in seen:
        continue
    stack = [p]
    seen.add(p)
    cl = []
    while stack:
        q = stack.pop()
        cl.append(q)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                r = (q[0] + dx, q[1] + dy)
                if r in pts_set and r not in seen:
                    seen.add(r)
                    stack.append(r)
    clusters.append(cl)

clusters.sort(key=len, reverse=True)
for cl in clusters[:14]:
    xs = [p[0] for p in cl]; ys = [p[1] for p in cl]
    print('cluster n=%3d  x[%d,%d] y[%d,%d]' % (len(cl), min(xs), max(xs), min(ys), max(ys)))
