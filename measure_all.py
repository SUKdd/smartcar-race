# -*- coding: utf-8 -*-
"""综合测量：输出绘制矢量图所需的全部几何数据（JSON）"""
from PIL import Image
import json

img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()

def is_white(p): return p[0] > 235 and p[1] > 235 and p[2] > 235
def is_bgblue(p): return abs(p[0]-6) < 30 and abs(p[1]-113) < 30 and abs(p[2]-209) < 30
def is_black(p): return p[0] < 75 and p[1] < 75 and p[2] < 75
def is_marker(p): return abs(p[0]-187) < 14 and abs(p[1]-224) < 14 and abs(p[2]-227) < 14
def is_cone(p): return abs(p[0]-4) < 26 and abs(p[1]-55) < 30 and abs(p[2]-173) < 34
def is_cyan(p):
    r, g, b = p
    return g > 150 and b > 150 and r < 130 and (g-r) > 60

out = {}

# ---------- 1. 白色路面区域：连通域 ----------
white = [[is_white(px[x, y]) for x in range(w)] for y in range(h)]
seen = [[False]*w for _ in range(h)]
comps = []
for y in range(h):
    for x in range(w):
        if white[y][x] and not seen[y][x]:
            stack = [(x, y)]; comp = []
            while stack:
                cx, cy = stack.pop()
                if cx < 0 or cy < 0 or cx >= w or cy >= h or seen[cy][cx] or not white[cy][cx]:
                    continue
                seen[cy][cx] = True; comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        stack.append((cx+dx, cy+dy))
            if len(comp) >= 200:
                xs = [c[0] for c in comp]; ys = [c[1] for c in comp]
                comps.append(dict(n=len(comp), x0=min(xs), x1=max(xs), y0=min(ys), y1=max(ys)))
comps.sort(key=lambda c: -c["n"])
out["white_regions"] = comps[:5]

# ---------- 2. 路面边界逐行扫描（左/右边缘）----------
road = comps[0] if comps else None
if road:
    # 用最大白色区域重建掩码做逐行扫描
    pass
# 直接逐行扫描白色（合并间隔<=6 的 run）
rows = []
for y in range(0, h, 2):
    runs = []; cur = None
    for x in range(w):
        t = is_white(px[x, y])
        if t and cur is None: cur = x
        if not t and cur is not None:
            if x-cur >= 3: runs.append([cur, x-1])
            cur = None
    if cur is not None: runs.append([cur, w-1])
    merged = []
    for r in runs:
        if merged and r[0]-merged[-1][1] <= 6: merged[-1][1] = r[1]
        else: merged.append(r)
    rows.append((y, merged))
out["white_rows"] = rows

# ---------- 3. 标记点 ----------
mfill = [[is_marker(px[x, y]) for x in range(w)] for y in range(h)]
mseen = [[False]*w for _ in range(h)]
markers = []
for y in range(h):
    for x in range(w):
        if mfill[y][x] and not mseen[y][x]:
            stack = [(x, y)]; comp = []
            while stack:
                cx, cy = stack.pop()
                if cx < 0 or cy < 0 or cx >= w or cy >= h or mseen[cy][cx] or not mfill[cy][cx]:
                    continue
                mseen[cy][cx] = True; comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        stack.append((cx+dx, cy+dy))
            if len(comp) >= 60:
                xs = [c[0] for c in comp]; ys = [c[1] for c in comp]
                markers.append(dict(n=len(comp), cx=round(sum(xs)/len(comp), 1), cy=round(sum(ys)/len(comp), 1),
                                    x0=min(xs), x1=max(xs), y0=min(ys), y1=max(ys)))
markers.sort(key=lambda m: (m["cy"], m["cx"]))
out["markers"] = markers

# ---------- 4. 锥桶 ----------
cfill = [[is_cone(px[x, y]) for x in range(w)] for y in range(h)]
cseen = [[False]*w for _ in range(h)]
cones = []
for y in range(h):
    for x in range(w):
        if cfill[y][x] and not cseen[y][x]:
            stack = [(x, y)]; comp = []
            while stack:
                cx, cy = stack.pop()
                if cx < 0 or cy < 0 or cx >= w or cy >= h or cseen[cy][cx] or not cfill[cy][cx]:
                    continue
                cseen[cy][cx] = True; comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        stack.append((cx+dx, cy+dy))
            if len(comp) >= 40:
                xs = [c[0] for c in comp]; ys = [c[1] for c in comp]
                cones.append(dict(n=len(comp), cx=round(sum(xs)/len(comp), 1), cy=round(sum(ys)/len(comp), 1),
                                  x0=min(xs), x1=max(xs), y0=min(ys), y1=max(ys)))
cones.sort(key=lambda c: (c["cy"], c["cx"]))
out["cones"] = cones

# ---------- 5. 环岛：以 (118,248) 为中心径向扫描 ----------
ring = []
cxr, cyr = 118, 248
for ang in range(0, 360, 10):
    import math
    a = math.radians(ang)
    last = None
    for r in range(0, 120):
        x = int(round(cxr + r*math.cos(a))); y = int(round(cyr + r*math.sin(a)))
        if 0 <= x < w and 0 <= y < h:
            if is_bgblue(px[x, y]):
                last = r
    ring.append((ang, last))
out["ring_radial"] = ring

# ---------- 6. 车库青色多边形边界 ----------
cyan_rows = []
for y in range(100, 420, 2):
    xs = [x for x in range(w) if is_cyan(px[x, y])]
    if xs:
        cyan_rows.append((y, min(xs), max(xs)))
out["cyan_rows"] = cyan_rows

# ---------- 7. 人行横道：y=360..400 黑色 run ----------
cross = []
for y in range(360, 405, 2):
    runs = []; cur = None
    for x in range(380, 483):
        t = is_black(px[x, y])
        if t and cur is None: cur = x
        if not t and cur is not None:
            if x-cur >= 2: runs.append((cur, x-1))
            cur = None
    if cur is not None: runs.append((cur, 482))
    if runs: cross.append((y, runs))
out["crosswalk"] = cross

# ---------- 8. 黑色线条：直道中心线 ----------
def black_runs_v(x, y0, y1, minlen=2):
    runs = []; cur = None
    for y in range(y0, y1):
        t = is_black(px[x, y])
        if t and cur is None: cur = y
        if not t and cur is not None:
            if y-cur >= minlen: runs.append((cur, y-1))
            cur = None
    if cur is not None and y1-cur >= minlen: runs.append((cur, y1-1))
    return runs

def black_runs_h(y, x0, x1, minlen=2):
    runs = []; cur = None
    for x in range(x0, x1):
        t = is_black(px[x, y])
        if t and cur is None: cur = x
        if not t and cur is not None:
            if x-cur >= minlen: runs.append((cur, x-1))
            cur = None
    if cur is not None and x1-cur >= minlen: runs.append((cur, x1-1))
    return runs

# 左直道 x=28..86 区间的黑色分布（逐列）
left_cols = {}
for x in range(20, 95):
    r = black_runs_v(x, 140, 470)
    if r: left_cols[x] = r
out["left_road_black_cols"] = left_cols
# 右直道 x=395..460
right_cols = {}
for x in range(395, 465):
    r = black_runs_v(x, 140, 380)
    if r: right_cols[x] = r
out["right_road_black_cols"] = right_cols

with open("geometry.json", "w") as f:
    json.dump(out, f)
print("white_regions:", out["white_regions"])
print("markers:", out["markers"])
print("cones:", out["cones"])
print("cyan rows sample:", out["cyan_rows"][:3], "...", out["cyan_rows"][-3:])
print("crosswalk sample:", out["crosswalk"][:4])
print("ring radial (ang, r):", out["ring_radial"])
