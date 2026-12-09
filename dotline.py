# -*- coding: utf-8 -*-
"""追踪顶部虚线轨迹：颜色 + 路径点"""
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()

# 探针：③→④→⑤ 路径中点
for name, (x, y) in [("mid34", (283, 90)), ("mid45", (207, 90)), ("q34a", (300, 108)), ("q34b", (265, 75)),
                     ("q45a", (225, 105)), ("q45b", (190, 90)), ("down5", (146, 184)), ("down5b", (120, 210)),
                     ("up3", (376, 138)), ("near2", (400, 150))]:
    print(f"{name} ({x},{y}): {px[x,y]}")

# 找虚线颜色：在 ③→④ 线段附近扫描非白非黑非蓝的像素
print("--- scan for dotted-line color along 3->4 ---")
import math
found = {}
for t in range(0, 101):
    x = int(324 + (242-324)*t/100); y = int(120 + (60-120)*t/100)
    for dx in range(-3, 4):
        for dy in range(-3, 4):
            p = px[x+dx, y+dy]
            r, g, b = p
            if r > 200 and g > 200 and b > 200: continue      # white
            if r < 80 and g < 80 and b < 80: continue          # black
            if abs(r-6) < 30 and abs(g-113) < 30 and abs(b-209) < 30: continue  # bg blue
            if abs(r-4) < 26 and abs(g-55) < 30 and abs(b-173) < 34: continue   # cone blue
            if abs(r-187) < 14 and abs(g-224) < 14 and abs(b-227) < 14: continue  # marker fill
            if g > 150 and b > 150 and r < 130 and (g-r) > 60: continue  # cyan
            key = (r//10*10, g//10*10, b//10*10)
            found[key] = found.get(key, 0) + 1
for k, v in sorted(found.items(), key=lambda kv: -kv[1])[:10]:
    print("  color~", k, "count", v)
