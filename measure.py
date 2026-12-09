# -*- coding: utf-8 -*-
"""量取关键尺寸（原图像素 -> mm）"""
import numpy as np, cv2, json

img = cv2.imread('x/word/media/image1.png')
H0, W0 = img.shape[:2]
SX, SY = 4000.0 / W0, 4400.0 / H0
b, g, r = img[:, :, 0].astype(int), img[:, :, 1].astype(int), img[:, :, 2].astype(int)
mn = np.minimum(np.minimum(b, g), r)
white = mn >= 230
blue = (b > 175) & (r < 70) & (g < 165)


def runs(mask_line):
    out, s = [], None
    for i, v in enumerate(mask_line):
        if v and s is None:
            s = i
        elif not v and s is not None:
            out.append((s, i - 1, i - s)); s = None
    if s is not None:
        out.append((s, len(mask_line) - 1, len(mask_line) - s))
    return out


print('== 白色路面宽度（横向扫描）==')
for y in [250, 300, 60]:
    rs = [t for t in runs(white[y]) if t[2] > 3]
    print(' y=%d(%4.0fmm): ' % (y, y * SY), ['%dpx=%.0fmm' % (w, w * SX) for a, b2, w in rs])
print('== 白色路面宽度（纵向扫描）==')
for x in [240, 60, 430]:
    rs = [t for t in runs(white[:, x]) if t[2] > 3]
    print(' x=%d(%4.0fmm): ' % (x, x * SX), ['%dpx=%.0fmm' % (w, w * SY) for a, b2, w in rs])

print('== 环岛（蓝盘）==')
n, lb, st, ce = cv2.connectedComponentsWithStats((blue * 255).astype(np.uint8), 8)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if 2000 < a < 6000:
        print('  直径 %.0f x %.0f mm  圆心 (%.0f, %.0f) mm' % (w * SX, h * SY, ce[i][0] * SX, ce[i][1] * SY))

print('== 车库（青色框）==')
cy = (g > 165) & (b > 175) & (r < 100)
n, lb, st, ce = cv2.connectedComponentsWithStats((cy * 255).astype(np.uint8), 8)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a > 500:
        print('  外框 %.0f x %.0f mm  bbox=(%.0f,%.0f)-(%.0f,%.0f) mm'
              % (w * SX, h * SY, x * SX, y * SY, (x + w) * SX, (y + h) * SY))

print('== 锥桶（蓝三角）==')
cone = (b > 120) & (r < 80) & (g < 100) & (np.maximum(np.maximum(b, g), r) < 200)
n, lb, st, ce = cv2.connectedComponentsWithStats((cone * 255).astype(np.uint8), 8)
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a > 100:
        print('  底宽%.0fmm 高%.0fmm 中心(%.0f, %.0f)mm' % (w * SX, h * SY, ce[i][0] * SX, ce[i][1] * SY))

print('== 人行横道（黑条）==')
blk = (np.maximum(np.maximum(b, g), r) < 90)
n, lb, st, ce = cv2.connectedComponentsWithStats((blk * 255).astype(np.uint8), 8)
bars = []
for i in range(1, n):
    x, y, w, h, a = st[i]
    if 20 < a < 200 and y > 300:
        bars.append((x, y, w, h))
bars.sort()
if bars:
    x0 = min(t[0] for t in bars); x1 = max(t[0] + t[2] for t in bars)
    y0 = min(t[1] for t in bars); y1 = max(t[1] + t[3] for t in bars)
    print('  条数 %d  区域 %.0f x %.0f mm  bbox=(%.0f,%.0f)-(%.0f,%.0f) mm  条宽%.0fmm 间距%.0fmm'
          % (len(bars), (x1 - x0) * SX, (y1 - y0) * SY, x0 * SX, y0 * SY, x1 * SX, y1 * SY,
             np.mean([t[2] for t in bars]) * SX,
             np.mean([bars[i + 1][0] - bars[i][0] for i in range(len(bars) - 1)]) * SX))

print('== 标记点坐标（原点=左上角，X向右，Y向下）==')
MK = {1: (371.0, 295.1), 2: (429.4, 154.9), 3: (324.3, 120.0), 4: (242.5, 59.8),
      5: (172.8, 119.9), 6: (120.5, 248.1), 7: (237.5, 394.3), 8: (429.4, 412.3)}
tab = {}
for k, (x, y) in MK.items():
    tab[k] = (round(x * SX), round(y * SY))
    print('  %d: X=%.0f  Y=%.0f mm' % (k, x * SX, y * SY))
json.dump(tab, open('_mk.json', 'w'))
