# -*- coding: utf-8 -*-
"""量测 preview_track.png 中左侧道路中心线（黑）的 x 位置，检查是否竖直。"""
from PIL import Image

im = Image.open('preview_track.png').convert('RGB')
PX = im.load()

for yy in range(640, 1360, 40):
    xs = [x for x in range(0, 620) if PX[x, yy][0] < 80 and PX[x, yy][1] < 80 and PX[x, yy][2] < 80]
    if xs:
        # 聚成簇
        clusters = []
        st = xs[0]; prev = xs[0]
        for v in xs[1:]:
            if v - prev > 6:
                clusters.append((st, prev)); st = v
            prev = v
        clusters.append((st, prev))
        print('y=%4d: %s' % (yy, clusters))
