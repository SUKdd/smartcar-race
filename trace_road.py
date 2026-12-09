# -*- coding: utf-8 -*-
"""追踪路面（白+黑）外轮廓 → 简化多边形，单位 px"""
from PIL import Image
import json, math

img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()

def is_bg(p):
    r, g, b = p
    return abs(r-6) < 28 and abs(g-113) < 28 and abs(b-209) < 28
def is_cone(p):
    r, g, b = p
    return abs(r-4) < 26 and abs(g-55) < 30 and abs(b-173) < 34
def is_cyan(p):
    r, g, b = p
    return g > 150 and b > 150 and r < 130 and (g-r) > 60
def is_marker(p):
    r, g, b = p
    return abs(r-187) < 14 and abs(g-224) < 14 and abs(b-227) < 14

# 路面掩码：非背景蓝/非锥桶蓝/非青/非标记填充
road = [[False]*w for _ in range(h)]
for y in range(h):
    for x in range(w):
        p = px[x, y]
        if not (is_bg(p) or is_cone(p) or is_cyan(p) or is_marker(p)):
            road[y][x] = True

# 找最大连通域（8 邻域）
seen = [[False]*w for _ in range(h)]
best = None
for y in range(h):
    for x in range(w):
        if road[y][x] and not seen[y][x]:
            stack = [(x, y)]; comp = []
            while stack:
                cx, cy = stack.pop()
                if cx < 0 or cy < 0 or cx >= w or cy >= h or seen[cy][cx] or not road[cy][cx]:
                    continue
                seen[cy][cx] = True; comp.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        stack.append((cx+dx, cy+dy))
            if best is None or len(comp) > len(best):
                best = comp
print("road component size:", len(best))
mainset = set(best)

# Moore 边界追踪：从最左最上的点开始
pts = sorted(best, key=lambda p: (p[1], p[0]))
start = pts[0]
# 保证起点在边界上（左侧背景为蓝）
def in_road(x, y):
    return 0 <= x < w and 0 <= y < h and (x, y) in mainset

# 摩尔邻域追踪（顺时针）
dirs = [(1,0),(1,1),(0,1),(-1,1),(-1,0),(-1,-1),(0,-1),(1,-1)]
# 从起点向左的邻域开始找边界
cx, cy = start
# 起点左侧应为非路面
boundary = [(cx, cy)]
# 初始方向：从西进入
d = 0
# 找第一个边界方向：从起点周围非路面像素
# 标准 Moore tracing: backtrack
import sys
sys.setrecursionlimit(100000)
visited_boundary = {(cx, cy)}
max_steps = 200000
steps = 0
while steps < max_steps:
    steps += 1
    # 从当前方向的反方向+1 开始扫描
    found = False
    for i in range(8):
        nd = (d + 1 + i) % 8 if False else (d - 1 + i) % 8
        dx, dy = dirs[nd]
        nx, ny = cx+dx, cy+dy
        if not in_road(nx, ny):
            # 这个方向遇到了非路面 → 边界转向
            d = nd
            # 前进到下一个路面像素（顺时针：取该方向的路面邻居）
            # 摩尔追踪：进入非路面格后，沿其顺时针找下一个路面格
            for j in range(8):
                md = (nd + 1 + j) % 8
                mdx, mdy = dirs[md]
                mx, my = cx+mdx, cy+mdy
                if in_road(mx, my):
                    cx, cy = mx, my
                    d = md
                    found = True
                    break
            if found: break
    if not found:
        break
    if (cx, cy) == start:
        break
    if (cx, cy) in visited_boundary:
        # 可能是自交，继续但记录
        pass
    visited_boundary.add((cx, cy))
    boundary.append((cx, cy))
    if len(boundary) > 50000:
        break
print("boundary points:", len(boundary))

# Douglas-Peucker 简化
def perp_dist(p, a, b):
    ax, ay = a; bx, by = b; px_, py_ = p
    dx, dy = bx-ax, by-ay
    L = math.hypot(dx, dy)
    if L == 0: return math.hypot(px_-ax, py_-ay)
    t = max(0, min(1, ((px_-ax)*dx + (py_-ay)*dy)/(L*L)))
    qx, qy = ax+t*dx, ay+t*dy
    return math.hypot(px_-qx, py_-qy)

def dp(points, eps):
    if len(points) < 3: return points
    a, b = points[0], points[-1]
    dmax = 0; idx = 0
    for i in range(1, len(points)-1):
        d = perp_dist(points[i], a, b)
        if d > dmax: dmax = d; idx = i
    if dmax > eps:
        left = dp(points[:idx+1], eps)
        right = dp(points[idx:], eps)
        return left[:-1] + right
    return [a, b]

# 边界点可能重复经过起点，去重连续
clean = []
for p in boundary:
    if not clean or p != clean[-1]:
        clean.append(p)
if len(clean) > 1 and clean[0] == clean[-1]:
    clean = clean[:-1]
print("clean boundary:", len(clean))
simp = dp(clean, 1.2)
print("simplified:", len(simp))
json.dump({"boundary": simp, "raw_len": len(clean)}, open("road_outline.json", "w"))
print("first 20:", simp[:20])
