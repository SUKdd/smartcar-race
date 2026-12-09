# -*- coding: utf-8 -*-
"""检测标记点圆(灰) / 锥桶(蓝三角) / 虚线轨迹(浅蓝) 位置"""
import numpy as np, cv2, json

img = cv2.imread('x/word/media/image1.png')
H, W = img.shape[:2]
b, g, r = img[:, :, 0].astype(int), img[:, :, 1].astype(int), img[:, :, 2].astype(int)
mx = np.maximum(np.maximum(b, g), r); mn = np.minimum(np.minimum(b, g), r)
sat = mx - mn

# 灰色圆：低饱和 + 中高亮度
gray = (sat < 40) & (mn > 120) & (mx < 245)
n, lab, st, ce = cv2.connectedComponentsWithStats((gray * 255).astype(np.uint8), 8)
print('--- gray circles ---')
circ = []
for i in range(1, n):
    x, y, w, h, a = st[i]
    if a > 60 and 0.6 < w / max(h, 1) < 1.6 and w < 40:
        circ.append((round(ce[i][0], 1), round(ce[i][1], 1), w, h, a))
for c in sorted(circ, key=lambda t: t[1]):
    print('  cent=(%.1f,%.1f) wh=%dx%d area=%d' % c)

# 锥桶：蓝色且位于白色区域内的独立小色块
blue = (b > 150) & (r < 120) & (sat > 60)
nb, lb, sb, cb = cv2.connectedComponentsWithStats((blue * 255).astype(np.uint8), 8)
print('--- small blue blobs (cones / ring-island interior) ---')
for i in range(1, nb):
    x, y, w, h, a = sb[i]
    if a > 40 and w < 200:
        print('  cent=(%.1f,%.1f) bbox=(%d,%d,%d,%d) area=%d' % (cb[i][0], cb[i][1], x, y, w, h, a))

# 浅蓝虚线：高亮度蓝
light = (b > 200) & (r < 200) & (sat > 30) & (mx > 200)
nl, ll, sl, cl = cv2.connectedComponentsWithStats((light * 255).astype(np.uint8), 8)
print('--- light-blue dotted blobs ---')
pts = []
for i in range(1, nl):
    x, y, w, h, a = sl[i]
    if a > 6:
        pts.append((round(cl[i][0], 1), round(cl[i][1], 1), a))
print('  count', len(pts))
for p in sorted(pts, key=lambda t: (t[1], t[0])):
    print('   (%.1f,%.1f) a=%d' % p)

# 青色车库框
cyan = (g > 150) & (b > 150) & (r < 160) & (sat > 40)
nc, lc, sc, cc = cv2.connectedComponentsWithStats((cyan * 255).astype(np.uint8), 8)
print('--- cyan blobs ---')
for i in range(1, nc):
    x, y, w, h, a = sc[i]
    if a > 40:
        print('  cent=(%.1f,%.1f) bbox=(%d,%d,%d,%d) area=%d' % (cc[i][0], cc[i][1], x, y, w, h, a))
