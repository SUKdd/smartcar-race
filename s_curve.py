# -*- coding: utf-8 -*-
"""底部 S 弯中心线逐行追踪"""
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
px = img.load()
def is_black(p): return p[0] < 75 and p[1] < 75 and p[2] < 75
print("=== bottom S-curve: black runs per row (y330-500) ===")
for y in range(330, 501, 2):
    runs = []; cur = None
    for x in range(20, 470):
        t = is_black(px[x, y])
        if t and cur is None: cur = x
        if not t and cur is not None:
            if x-cur >= 2: runs.append((cur, x-1))
            cur = None
    if cur is not None: runs.append((cur, 469))
    if runs:
        print(f"y={y}: {runs}")
