# -*- coding: utf-8 -*-
"""全图黑色像素连通域 → 线段清单"""
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()
def is_black(p): return p[0] < 75 and p[1] < 75 and p[2] < 75

black = [[is_black(px[x, y]) for x in range(w)] for y in range(h)]
seen = [[False]*w for _ in range(h)]
comps = []
for y in range(h):
    for x in range(w):
        if black[y][x] and not seen[y][x]:
            stack = [(x, y)]; comp = []
            while stack:
                cx, cy = stack.pop()
                if cx < 0 or cy < 0 or cx >= w or cy >= h or seen[cy][cx] or not black[cy][cx]:
                    continue
                seen[cy][cx] = True; comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        stack.append((cx+dx, cy+dy))
            if len(comp) >= 8:
                xs = [c[0] for c in comp]; ys = [c[1] for c in comp]
                comps.append((len(comp), min(xs), max(xs), min(ys), max(ys)))
comps.sort(key=lambda c: -c[0])
print(f"total black components >=8px: {len(comps)}")
for n, x0, x1, y0, y1 in comps:
    print(f"n={n:5d} bbox x{x0}-{x1} y{y0}-{y1} (w={x1-x0+1}, h={y1-y0+1})")
