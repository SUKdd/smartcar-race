"""可视化 comp0（S弯+U弯中心线）拓扑：端点/分叉点 + 3倍放大渲染。"""
import json
from PIL import Image

d = json.load(open('black_comps_full.json'))
comps = d['comps']
pix = set((a, b) for a, b in comps[0])   # comp0

# 端点 / 分叉点检测（8邻域度数）
pts = {}
for (x, y) in pix:
    n = 0
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if (dx or dy) and (x+dx, y+dy) in pix:
                n += 1
    pts[(x, y)] = n

ends = [p for p, n in pts.items() if n == 1]
forks = [p for p, n in pts.items() if n >= 3]
print(f"comp0 像素数={len(pix)}  端点={len(ends)}  分叉点(度>=3)={len(forks)}")
print("端点:", sorted(ends))
print("分叉点:", sorted(forks)[:40])

# 3x 放大渲染
S = 3
im = Image.new('RGB', (480*S, 528*S), (240, 240, 240))
for (x, y) in pix:
    for dx in range(S):
        for dy in range(S):
            im.putpixel(((x+3)*S+dx, (y+3)*S+dy), (0, 0, 0))
im.save('vis_comp0.png')
print("saved vis_comp0.png")
