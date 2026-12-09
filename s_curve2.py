"""逐行扫描 comp0(S弯+左竖下段+底部U弯) 还原中心线几何。"""
import json
from PIL import Image

IM = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
W, H = IM.size
px = IM.load()
OFF = 3


def is_black(c):
    return c[0] < 105 and c[1] < 105 and c[2] < 105


def at(x, y):
    return px[x-OFF, y-OFF]


# comp0 bbox: x[51,423] y[305,467]
print("=== 逐行扫描 y=305..470，列出黑色段中心 x ===")
for y in range(305, 471, 3):
    segs = []
    s = None
    for x in range(40, 470):
        b = is_black(at(x, y))
        if b and s is None:
            s = x
        elif not b and s is not None:
            if x - s >= 2:
                segs.append((s + x - 1) / 2.0)
            s = None
    if s is not None:
        segs.append((s + 469) / 2.0)
    if segs:
        print(f"  y={y:3d}: " + "  ".join(f"{v:7.1f}" for v in segs))

print()
print("=== 顶部横路段 comp2/comp4 细扫 ===")
for y in range(86, 100, 2):
    segs = []
    s = None
    for x in range(40, 470):
        b = is_black(at(x, y))
        if b and s is None:
            s = x
        elif not b and s is not None:
            segs.append((s, x-1)); s = None
    if s is not None:
        segs.append((s, 469))
    print(f"  y={y:3d}: " + "  ".join(f"[{a}-{b}]" for a, b in segs))

print()
print("=== 左竖线 x=51..56 各列黑色 y 范围 ===")
for x in range(50, 58):
    ys = [y for y in range(80, 480) if is_black(at(x, y))]
    if ys:
        # 分连续段
        segs = []
        st = ys[0]; prev = ys[0]
        for v in ys[1:]:
            if v - prev > 3:
                segs.append((st, prev)); st = v
            prev = v
        segs.append((st, prev))
        print(f"  x={x}: " + "  ".join(f"y{a}-{b}" for a, b in segs))

print()
print("=== 右竖线 x=422..429 各列黑色 y 范围 ===")
for x in range(422, 430):
    ys = [y for y in range(80, 480) if is_black(at(x, y))]
    if ys:
        segs = []
        st = ys[0]; prev = ys[0]
        for v in ys[1:]:
            if v - prev > 3:
                segs.append((st, prev)); st = v
            prev = v
        segs.append((st, prev))
        print(f"  x={x}: " + "  ".join(f"y{a}-{b}" for a, b in segs))

print()
print("=== 车库起点虚线 / 斜线 / 人行横道复核 ===")
print("斜线 comp3: 采样 (398,171)->(341,261)")
for t in [0, .25, .5, .75, 1.0]:
    x = int(398 + (341-398)*t); y = int(171 + (261-171)*t)
    print(f"  t={t:.2f} ({x},{y}): {at(x,y)}  ({x+22},{y}): {at(x+22,y)}")
print("人行横道 y=382 各条纹 x 范围:")
segs = []; s = None
for x in range(395, 460):
    b = is_black(at(x, 382))
    if b and s is None:
        s = x
    elif not b and s is not None:
        segs.append((s, x-1)); s = None
if s is not None:
    segs.append((s, 459))
print("  " + "  ".join(f"[{a}-{b}]" for a, b in segs))
print("车库起点虚线 y=260,261,262:")
for y in (259, 260, 261, 262, 263):
    segs = []; s = None
    for x in range(335, 400):
        b = is_black(at(x, y))
        if b and s is None:
            s = x
        elif not b and s is not None:
            segs.append((s, x-1)); s = None
    if s is not None:
        segs.append((s, 399))
    print(f"  y={y}: " + "  ".join(f"[{a}-{b}]" for a, b in segs))
