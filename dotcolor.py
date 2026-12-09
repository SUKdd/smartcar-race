# -*- coding: utf-8 -*-
"""精确定位虚线点颜色：扫描 ③→④ 中点附近"""
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
px = img.load()
print("--- region around (283,90) ---")
for y in range(82, 100):
    row = ""
    for x in range(272, 296):
        r, g, b = px[x, y]
        if r > 245 and g > 245 and b > 245: row += "."
        elif r < 80 and g < 80 and b < 80: row += "#"
        elif abs(r-6) < 30 and abs(g-113) < 30 and abs(b-209) < 30: row += " "
        else: row += "o"
    print(f"y={y}: {row}")
print("--- sample dot pixels ---")
cnt = {}
for y in range(82, 100):
    for x in range(272, 296):
        r, g, b = px[x, y]
        if not (r > 245 and g > 245 and b > 245) and not (r < 80 and g < 80 and b < 80) and not (abs(r-6) < 30 and abs(g-113) < 30 and abs(b-209) < 30):
            key = (r, g, b)
            cnt[key] = cnt.get(key, 0) + 1
for k, v in sorted(cnt.items(), key=lambda kv: -kv[1])[:8]:
    print("  ", k, v)
