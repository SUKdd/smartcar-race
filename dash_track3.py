"""逐像素提取虚线轨迹像素（排除白/蓝/青/黑/深蓝/标记圆），输出坐标。"""
import json
from PIL import Image

IM = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
px = IM.load()
OFF = 3
BG = (6, 113, 209); CY = (6, 192, 209); DB = (4, 55, 173); MK = (187, 224, 227)


def at(x, y):
    return px[x-OFF, y-OFF]


markers = [(242.5, 59.9), (172.8, 119.7), (324.2, 119.8), (429.3, 154.9),
           (120.5, 248.2), (371.1, 295.1), (237.5, 394.4), (429.3, 412.3)]
cones = [(319.0, 69.4), (171.4, 71.0), (241.1, 119.7)]


def near(c, t, tol=45):
    return abs(c[0]-t[0]) < tol and abs(c[1]-t[1]) < tol and abs(c[2]-t[2]) < tol


def in_disc(x, y, cx, cy, r):
    return (x-cx)**2 + (y-cy)**2 <= r*r


dash = []
for y in range(42, 152):
    for x in range(100, 365):
        c = at(x, y)
        if near(c, BG) or near(c, CY) or near(c, DB):
            continue
        if c[0] < 110 and c[1] < 110 and c[2] < 110:
            continue
        if c[0] > 250 and c[1] > 250 and c[2] > 250:
            continue
        if any(in_disc(x, y, mx, my, 13) for mx, my in markers):
            continue
        if any(in_disc(x, y, cx, cy, 13) for cx, cy in cones):
            continue
        dash.append((x, y, c))

print(f"虚线候选像素 {len(dash)}")
from collections import Counter
cnt = Counter((c[0]//16*16, c[1]//16*16, c[2]//16*16) for x, y, c in dash)
for k, v in cnt.most_common(10):
    print("  ", k, v)

print()
print("=== 逐行 ? 像素 x 坐标 (y 42..150) ===")
rows = {}
for x, y, c in dash:
    rows.setdefault(y, []).append(x)
for y in sorted(rows):
    xs = sorted(rows[y])
    # 聚成段
    segs = []
    st = xs[0]; prev = xs[0]
    for v in xs[1:]:
        if v - prev > 2:
            segs.append((st, prev)); st = v
        prev = v
    segs.append((st, prev))
    print(f"{y:3d} " + "  ".join(f"{a}-{b}" if a != b else f"{a}" for a, b in segs))
