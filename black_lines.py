"""提取黑色元素（中心线/人行横道/车库虚线/斜线）的闭合轮廓。"""
import json
from collections import deque
from PIL import Image

IM = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
W, H = IM.size
px = IM.load()
OFFX = OFFY = 3


def close(c, t, tol=40):
    return abs(c[0]-t[0]) < tol and abs(c[1]-t[1]) < tol and abs(c[2]-t[2]) < tol


BG = (6, 113, 209)
CY = (6, 192, 209)
DB = (4, 55, 173)      # 深蓝（环岛/锥桶）
MK = (187, 224, 227)   # 标记点填充

markers = [(242.5, 59.9), (172.8, 119.7), (324.2, 119.8), (429.3, 154.9),
           (120.5, 248.2), (371.1, 295.1), (237.5, 394.4), (429.3, 412.3)]


def in_mark(x, y, r=15):
    for mx, my in markers:
        if (x-mx)**2 + (y-my)**2 < r*r:
            return True
    return False


def is_black(c):
    # 暗且不偏蓝/青
    return c[0] < 105 and c[1] < 105 and c[2] < 105


mask = [[0]*W for _ in range(H)]
for y in range(H):
    for x in range(W):
        c = px[x, y]
        if is_black(c) and not in_mark(x+OFFX, y+OFFY):
            mask[y][x] = 1

# 连通域（8 邻域）
lab = [[0]*W for _ in range(H)]
comps = []
cid = 0
for y in range(H):
    for x in range(W):
        if mask[y][x] and not lab[y][x]:
            cid += 1
            q = deque([(x, y)])
            lab[y][x] = cid
            pix = []
            while q:
                cx, cy = q.popleft()
                pix.append((cx, cy))
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        nx, ny = cx+dx, cy+dy
                        if 0 <= nx < W and 0 <= ny < H and mask[ny][nx] and not lab[ny][nx]:
                            lab[ny][nx] = cid
                            q.append((nx, ny))
            comps.append(pix)

comps.sort(key=len, reverse=True)
print(f"黑色连通域数: {len(comps)}")
for i, p in enumerate(comps[:40]):
    xs = [q[0] for q in p]; ys = [q[1] for q in p]
    print(f"  comp{i}: n={len(p):5d}  x[{min(xs):3d},{max(xs):3d}] y[{min(ys):3d},{max(ys):3d}]")

json.dump({'comps': comps}, open('black_comps_full.json', 'w'))
