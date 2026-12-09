# -*- coding: utf-8 -*-
import numpy as np, cv2
img = cv2.imread('x/word/media/image1.png')
# 横扫一条穿过黑色粗线的行，看过渡像素
for y in [110, 200, 260]:
    row = img[y]
    print('--- y=%d ---' % y)
    for x in range(60, 140):
        b, g, r = row[x]
        if not (abs(int(b) - 208) < 12 and abs(int(g) - 112) < 12 and r < 12) and not (r > 230):
            print('  x=%d  RGB(%d,%d,%d)' % (x, r, g, b))
