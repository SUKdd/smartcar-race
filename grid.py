# -*- coding: utf-8 -*-
"""给赛道图叠加坐标网格，便于精确读点"""
import numpy as np, cv2

img = cv2.imread('x/word/media/image1.png')
H, W = img.shape[:2]
big = cv2.resize(img, (W * 2, H * 2), interpolation=cv2.INTER_NEAREST)
for x in range(0, W, 25):
    c = (0, 0, 255) if x % 100 == 0 else (0, 200, 255)
    cv2.line(big, (x * 2, 0), (x * 2, H * 2), c, 1)
    if x % 50 == 0:
        cv2.putText(big, str(x), (x * 2 + 2, 14), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255), 1)
for y in range(0, H, 25):
    c = (0, 0, 255) if y % 100 == 0 else (0, 200, 255)
    cv2.line(big, (0, y * 2), (W * 2, y * 2), c, 1)
    if y % 50 == 0:
        cv2.putText(big, str(y), (2, y * 2 + 12), cv2.FONT_HERSHEY_SIMPLEX, 0.35, (0, 0, 255), 1)
cv2.imwrite('_grid_full.png', big)
# 四象限裁剪
cv2.imwrite('_grid_TL.png', big[0:H, 0:W])
cv2.imwrite('_grid_TR.png', big[0:H, W:])
cv2.imwrite('_grid_BL.png', big[H:, 0:W])
cv2.imwrite('_grid_BR.png', big[H:, W:])
print('ok', big.shape)
