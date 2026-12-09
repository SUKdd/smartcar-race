"""提取避障区虚线轨迹：在 loop0 内找非背景蓝/非标记圆/非锥桶的浅色像素，连接成曲线。"""
import json
from PIL import Image

IM = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
px = IM.load()
OFF = 3
BG = (6, 113, 209)


def at(x, y):
    return px[x-OFF, y-OFF]


def is_bg(c):
    return abs(c[0]-BG[0]) < 45 and abs(c[1]-BG[1]) < 45 and abs(c[2]-BG[2]) < 45


markers = {'4': (242.5, 59.9), '5': (172.8, 119.7), '3': (324.2, 119.8),
           '6': (120.5, 248.2), '1': (371.1, 295.1)}
cones = [(319.0, 69.4), (171.4, 71.0), (241.1, 119.7)]


def in_disc(x, y, cx, cy, r):
    return (x-cx)**2 + (y-cy)**2 <= r*r


# 虚线像素：非背景蓝，且在避障区范围 (x 85..400, y 122..170) 内
pts = []
for y in range(120, 172):
    for x in range(84, 402):
        c = at(x, y)
        if is_bg(c):
            continue
        if any(in_disc(x, y, mx, my, 14) for mx, my in markers.values()):
            continue
        if any(in_disc(x, y, cx, cy, 14) for cx, cy in cones):
            continue
        # 排除道路白（虚线轨迹不应在道路上；避障区外不算）
        pts.append((x, y, c))

print(f"候选像素 {len(pts)}")
# 颜色直方图
from collections import Counter
cnt = Counter()
for x, y, c in pts:
    cnt[(c[0]//20*20, c[1]//20*20, c[2]//20*20)] += 1
for k, v in cnt.most_common(12):
    print("  ", k, v)

# ASCII 图
grid = {}
for x, y, c in pts:
    grid[(x, y)] = c
print()
print("=== 避障区 ASCII (x 84..402 step2, y 120..170 step2) ===")
for y in range(120, 172, 2):
    row = ''
    for x in range(84, 402, 2):
        if (x, y) in grid:
            c = grid[(x, y)]
            row += 'o' if c[0] > 180 else 'O'
        elif (x+1, y) in grid or (x, y+1) in grid or (x+1, y+1) in grid:
            row += '.'
        else:
            row += ' '
    print(f"{y:3d} {row}")
