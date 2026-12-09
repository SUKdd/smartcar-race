# -*- coding: utf-8 -*-
"""分析赛道示意图 image1.png：色彩分类 + 几何提取"""
import numpy as np, cv2, json, sys

img = cv2.imread('x/word/media/image1.png')  # BGR
H, W = img.shape[:2]
print('size', W, 'x', H)

# 颜色直方图（量化到 8 级）
q = (img // 32) * 32
cols, cnts = np.unique(q.reshape(-1, 3), axis=0, return_counts=True)
order = np.argsort(-cnts)
print('--- top colors (BGR) ---')
for i in order[:12]:
    b, g, r = cols[i]
    print('  RGB(%3d,%3d,%3d)  %6.2f%%' % (r, g, b, 100.0 * cnts[i] / (W * H)))

# 分类掩码
b, g, r = img[:, :, 0].astype(int), img[:, :, 1].astype(int), img[:, :, 2].astype(int)
mx = np.maximum(np.maximum(b, g), r)
mn = np.minimum(np.minimum(b, g), r)
sat = mx - mn

white = (mn > 200)                       # 白色赛道
black = (mx < 90)                        # 黑色线
blue = (b > 150) & (r < 120) & (sat > 60)   # 蓝色背景
cyan = (g > 150) & (b > 150) & (r < 150) & (sat > 40)  # 青色车库框
print('white %.2f%%  black %.2f%%  blue %.2f%%  cyan %.2f%%' % (
    100 * white.mean(), 100 * black.mean(), 100 * blue.mean(), 100 * cyan.mean()))

# 蓝色背景包围盒 = 场地边界
ys, xs = np.where(blue | white | black | cyan)
print('field bbox: x %d..%d  y %d..%d' % (xs.min(), xs.max(), ys.min(), ys.max()))

cv2.imwrite('_mask_white.png', (white * 255).astype(np.uint8))
cv2.imwrite('_mask_black.png', (black * 255).astype(np.uint8))
cv2.imwrite('_mask_cyan.png', (cyan * 255).astype(np.uint8))

# 白色赛道连通域
n, lab, stats, cent = cv2.connectedComponentsWithStats((white * 255).astype(np.uint8), 8)
print('--- white components ---')
for i in range(1, n):
    x, y, w, h, a = stats[i]
    if a > 200:
        print('  #%d area=%d bbox=(%d,%d,%d,%d) cent=(%.0f,%.0f)' % (i, a, x, y, w, h, cent[i][0], cent[i][1]))

# 黑色连通域（找标记点圆圈/文字/线）
n2, lab2, st2, ce2 = cv2.connectedComponentsWithStats((black * 255).astype(np.uint8), 8)
print('--- black components (area>50) ---')
comps = []
for i in range(1, n2):
    x, y, w, h, a = st2[i]
    if a > 50:
        comps.append((a, x, y, w, h, ce2[i]))
comps.sort(reverse=True)
for a, x, y, w, h, c in comps[:40]:
    print('  area=%5d bbox=(%3d,%3d,%3d,%3d) cent=(%.0f,%.0f) wh_ratio=%.2f' % (a, x, y, w, h, c[0], c[1], w / max(h, 1)))
