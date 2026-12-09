# -*- coding: utf-8 -*-
"""采样关键颜色"""
import numpy as np, cv2
img = cv2.imread('x/word/media/image1.png')
def s(x, y, n=3):
    p = img[y - n:y + n + 1, x - n:x + n + 1].reshape(-1, 3).mean(0)
    b, g, r = p
    return '#%02X%02X%02X (RGB %d,%d,%d)' % (int(round(r)), int(round(g)), int(round(b)), int(round(r)), int(round(g)), int(round(b)))
print('背景蓝 (5,5)        ', s(5, 5))
print('背景蓝 (240,520)    ', s(240, 520))
print('白色赛道 (60,150)   ', s(60, 150))
print('白色赛道 (450,300)  ', s(450, 300))
print('环岛内蓝 (117,247)  ', s(117, 247, 12))
print('青色框 (372,200)    ', s(372, 200, 1))
print('锥桶 (319,68)       ', s(319, 68, 4))
print('标记点圆内 (429,155)', s(429, 155, 5))
print('标记点圆边 (429,155)+r', s(429, 144, 1))
# 逐点扫描圆环找轮廓色
cx, cy = 429, 155
for rr in range(6, 16):
    print('  r=%d  %s' % (rr, s(cx, cy - rr, 0)))
print('数字像素 (429,155)中心', s(429, 155, 1))
# 虚线轨迹浅蓝
print('浅蓝虚线 (250,66)   ', s(250, 66, 1))
# 黑色
print('黑线 (300,110)      ', s(300, 110, 1))
