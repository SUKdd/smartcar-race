# -*- coding: utf-8 -*-
"""全图圆点轨迹检测（紧致检测器），ASCII 总览"""
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()

def is_dot(p):
    r, g, b = p
    return (195 <= r <= 245 and 225 <= g <= 246 and 228 <= b <= 246 and b >= r - 5)

print("=== full-image dot map, cell=6px ===")
for y in range(0, h, 6):
    line = ""
    for x in range(0, w, 6):
        cnt = sum(1 for dy in range(6) for dx in range(6) if x+dx < w and y+dy < h and is_dot(px[x+dx, y+dy]))
        line += "o" if cnt >= 4 else ("." if cnt >= 1 else " ")
    print(f"y={y:3d}|{line}")
