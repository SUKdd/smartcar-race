# -*- coding: utf-8 -*-
import numpy as np, cv2
img = cv2.imread('x/word/media/image1.png')
def mode(x0, y0, x1, y1, label):
    reg = img[y0:y1, x0:x1].reshape(-1, 3)
    q = (reg // 8) * 8
    cols, cnts = np.unique(q, axis=0, return_counts=True)
    o = np.argsort(-cnts)
    out = []
    for i in o[:4]:
        b, g, r = cols[i]
        out.append('#%02X%02X%02X:%d' % (r, g, b, cnts[i]))
    print('%-22s %s' % (label, '  '.join(out)))

mode(0, 0, 30, 30, '背景蓝')
mode(300, 250, 340, 280, '?中部')
mode(430, 250, 470, 300, '右侧白色区')
mode(336, 150, 346, 410, '车库左竖框')
mode(396, 150, 406, 410, '车库右竖框')
mode(150, 55, 195, 90, '锥桶区')
mode(420, 145, 440, 166, '标记2圆')
mode(230, 300, 250, 320, '?')
mode(100, 220, 135, 275, '环岛')
mode(180, 380, 300, 410, 'S弯下方白')
# 黑色像素取样
b, g, r = img[:, :, 0].astype(int), img[:, :, 1].astype(int), img[:, :, 2].astype(int)
blk = np.where((b < 60) & (g < 60) & (r < 60))
print('纯黑像素数', len(blk[0]), '样本', img[blk[0][0], blk[1][0]])
# 浅蓝虚线：在障碍区 x150..340 y50..135 找高亮蓝
reg = img[50:135, 150:340].reshape(-1, 3)
sel = reg[(reg[:, 0].astype(int) > 200) & (reg[:, 2].astype(int) < 230) & (reg[:, 2].astype(int) > 150)]
print('虚线候选色数', len(sel), sel[:5] if len(sel) else '')
