# -*- coding: utf-8 -*-
"""环岛区域黑线精确测量 + 顶部虚线路线 + 左直道中心线虚实"""
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()
def is_black(p): return p[0] < 75 and p[1] < 75 and p[2] < 75

# 1) 环岛区域：逐列黑色 run (y150-345)
print("=== ring area: black runs per column (x20-230, y150-345) ===")
for x in range(20, 231, 2):
    runs = []; cur = None
    for y in range(150, 346):
        t = is_black(px[x, y])
        if t and cur is None: cur = y
        if not t and cur is not None:
            if y - cur >= 2: runs.append((cur, y-1))
            cur = None
    if cur is not None and 346-cur >= 2: runs.append((cur, 345))
    if runs:
        # 合并相近 run
        mg = []
        for r in runs:
            if mg and r[0]-mg[-1][1] <= 4: mg[-1] = (mg[-1][0], r[1])
            else: mg.append(r)
        print(f"x={x}: {mg}")
