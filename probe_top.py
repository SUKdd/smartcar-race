"""探测顶部横路中心线中段、标记点圆内文字颜色、锥桶/虚线颜色。"""
from PIL import Image

IM = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
px = IM.load()
OFF = 3


def at(x, y):
    return px[x-OFF, y-OFF]


print("=== 顶部横路 y=70 行, x=100..380 每 10px ===")
for x in range(100, 381, 10):
    print(f"  x={x:3d}: {at(x,70)}")

print()
print("=== y=85 行 ===")
for x in range(100, 381, 20):
    print(f"  x={x:3d}: {at(x,85)}")

print()
print("=== 标记点 ②(429,155) 圆内扫描 (r=12) ===")
found = {}
for dy in range(-13, 14):
    for dx in range(-13, 14):
        if dx*dx+dy*dy <= 144:
            c = at(429+dx, 155+dy)
            found[c] = found.get(c, 0)+1
for c, n in sorted(found.items(), key=lambda kv: -kv[1])[:8]:
    print(f"  {c} x{n}")

print()
print("=== 标记点 ①(371,295) 圆内扫描 ===")
found = {}
for dy in range(-13, 14):
    for dx in range(-13, 14):
        if dx*dx+dy*dy <= 144:
            c = at(371+dx, 295+dy)
            found[c] = found.get(c, 0)+1
for c, n in sorted(found.items(), key=lambda kv: -kv[1])[:8]:
    print(f"  {c} x{n}")

print()
print("=== 锥桶 (319,69) 区域 ===")
found = {}
for dy in range(-14, 15):
    for dx in range(-9, 10):
        c = at(319+dx, 69+dy)
        found[c] = found.get(c, 0)+1
for c, n in sorted(found.items(), key=lambda kv: -kv[1])[:8]:
    print(f"  {c} x{n}")

print()
print("=== 虚线轨迹探测: ③(324,120)→④(242,60) 中点附近 ===")
for t in [0.0, 0.15, 0.3, 0.45, 0.6, 0.75, 0.9, 1.0]:
    x = int(324 + (242-324)*t); y = int(120 + (60-120)*t)
    print(f"  t={t:.2f} ({x},{y}): {at(x,y)}")

print()
print("=== 避障区内非蓝非标记像素分布 (y 122..160, x 85..400) ===")
BG = (6, 113, 209)
for y in range(126, 162, 6):
    row = []
    for x in range(85, 400, 4):
        c = at(x, y)
        if abs(c[0]-BG[0]) < 40 and abs(c[1]-BG[1]) < 40 and abs(c[2]-BG[2]) < 40:
            row.append('.')
        else:
            row.append('#')
    print(f"  y={y:3d} " + ''.join(row))
