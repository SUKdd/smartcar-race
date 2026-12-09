# -*- coding: utf-8 -*-
"""顶部虚线轨迹完整检测：浅色非白像素分布"""
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()

def is_dot(p):
    r, g, b = p
    if r > 246 and g > 246 and b > 246: return False   # white
    if r < 90 and g < 90 and b < 90: return False      # black
    if abs(r-6) < 30 and abs(g-113) < 30 and abs(b-209) < 30: return False  # bg blue
    if abs(r-4) < 26 and abs(g-55) < 30 and abs(b-173) < 34: return False   # cone blue
    if abs(r-187) < 16 and abs(g-224) < 16 and abs(b-227) < 16: return False  # marker fill
    if g > 150 and b > 150 and r < 130 and (g-r) > 60: return False  # cyan
    # 浅色蓝灰（虚线轨迹）
    return r > 150 and g > 190 and b > 195 and b >= r - 20

# 顶部区域 ASCII（y40-150, x110-370），cell 3px
print("=== dotted path map (y40-150, x110-370), cell=3px ===")
for y in range(40, 151, 3):
    line = ""
    for x in range(110, 371, 3):
        cnt = 0
        for dy in range(3):
            for dx in range(3):
                if is_dot(px[x+dx, y+dy]): cnt += 1
        line += "o" if cnt >= 3 else ("." if cnt >= 1 else " ")
    print(f"y={y:3d}|{line}")
