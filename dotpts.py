# -*- coding: utf-8 -*-
"""精确提取顶部虚线点（剔除黑线抗锯齿），输出点序列"""
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()

def is_black(p): return p[0] < 100 and p[1] < 100 and p[2] < 100
def is_light(p):
    r, g, b = p
    return r >= 190 and g >= 222 and b >= 226 and not (r > 248 and g > 248 and b > 248)

# 黑像素掩码
blackm = [[is_black(px[x, y]) for x in range(w)] for y in range(h)]

# 顶部区域找亮点，且 4px 内无黑像素
pts = []
for y in range(45, 156):
    for x in range(120, 365):
        if is_light(px[x, y]):
            near_black = False
            for dy in range(-4, 5):
                for dx in range(-4, 5):
                    xx, yy = x+dx, y+dy
                    if 0 <= xx < w and 0 <= yy < h and blackm[yy][xx]:
                        near_black = True; break
                if near_black: break
            if not near_black:
                pts.append((x, y))
print(f"light pts (no black nearby): {len(pts)}")

# 连通域（8 邻域，间距<=2）
seen = set(); comps = []
ps = set(pts)
for p in pts:
    if p in seen: continue
    stack = [p]; comp = []
    while stack:
        c = stack.pop()
        if c in seen: continue
        seen.add(c); comp.append(c)
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-2, -1, 0, 1, 2):
                q = (c[0]+dx, c[1]+dy)
                if q in ps and q not in seen: stack.append(q)
    if len(comp) >= 4:
        xs = [c[0] for c in comp]; ys = [c[1] for c in comp]
        comps.append((len(comp), sum(xs)/len(comp), sum(ys)/len(comp), min(xs), max(xs), min(ys), max(ys)))
comps.sort(key=lambda c: (c[2], c[1]))
print(f"components: {len(comps)}")
for c in comps:
    print(f"  n={c[0]:3d} center=({c[1]:6.1f},{c[2]:6.1f}) bbox x{c[3]}-{c[4]} y{c[5]}-{c[6]}")
