# -*- coding: utf-8 -*-
"""检查左侧 x105-150, y85-150 的圆点到底是什么 + 用紧致检测器重画虚线图"""
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
px = img.load()

def is_dot(p):
    r, g, b = p
    return (195 <= r <= 245 and 225 <= g <= 246 and 228 <= b <= 246 and b >= r - 5)

print("=== tight dot map (y40-160, x100-380), cell=3px ===")
for y in range(40, 161, 3):
    line = ""
    for x in range(100, 381, 3):
        cnt = sum(1 for dy in range(3) for dx in range(3) if is_dot(px[x+dx, y+dy]))
        line += "o" if cnt >= 3 else ("." if cnt >= 1 else " ")
    print(f"y={y:3d}|{line}")
