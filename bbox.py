import json

C = json.load(open('contours.json'))

def bbox(loop):
    xs = [p[0] for p in loop['pts']]
    ys = [p[1] for p in loop['pts']]
    return min(xs), max(xs), min(ys), max(ys), (max(xs)-min(xs)), (max(ys)-min(ys))

names = {0: 'inner_field(避障区)', 1: 'road_outer(路面外轮廓)', 2: 'roundabout(环岛)'}
for i in (0, 1, 2):
    x0, x1, y0, y1, w, h = bbox(C[i])
    print(f"loop{i} {names[i]:22s} x[{x0:7.2f},{x1:7.2f}] y[{y0:7.2f},{y1:7.2f}]  w={w:6.2f}px h={h:6.2f}px  ratio={w/h:.4f}")

# 最外侧边界 = loop1 的包围盒
x0, x1, y0, y1, w, h = bbox(C[1])
print()
print(f"外接包围盒: {w} x {h} px   比例 w:h = {w/h:.4f}")
print(f"目标 400 x 440 cm 比例 = {400/440:.4f}")
print(f"等比缩放(宽=400): scale_x={400/w:.4f} -> h={h*400/w:.1f}cm")
print(f"等比缩放(高=440): scale_y={440/h:.4f} -> w={w*440/h:.1f}cm")
print(f"各向异性(400x440): sx={400/w:.4f} sy={440/h:.4f}  失真={abs((400/w)/(440/h)-1)*100:.2f}%")

# 道路宽度抽样：用 loop1-loop0 不好直接测，改为扫描若干行/列的"白像素跨度"
from PIL import Image
im = Image.open('image1.png').convert('RGB')
IM = im.crop((3, 3, 480, 527))
W, H = IM.size
px = IM.load()
BG = (6, 113, 209); CY = (6, 192, 209)

def is_road(c):
    return not (abs(c[0]-BG[0])<40 and abs(c[1]-BG[1])<40 and abs(c[2]-BG[2])<40) and \
           not (abs(c[0]-CY[0])<40 and abs(c[1]-CY[1])<40 and abs(c[2]-CY[2])<40)

# 横向道路中心线 y≈100（顶部横路），量左、中、右三段宽度
def row_span(y):
    runs = []
    s = None
    for x in range(W):
        if is_road(px[x, y]):
            if s is None:
                s = x
        else:
            if s is not None:
                runs.append((s, x-1, x-s)); s = None
    if s is not None:
        runs.append((s, W-1, W-s))
    return runs

for y in (60, 100, 140, 200, 300, 380, 460, 490):
    r = row_span(y)
    print(f"y={y:3d}: " + "  ".join(f"[{a}-{b} w={w}]" for a, b, w in r))
