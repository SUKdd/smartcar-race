# -*- coding: utf-8 -*-
"""赛道示意图 -> 矢量图 (SVG)  真实尺寸 4000mm x 4400mm"""
import numpy as np, cv2, json, os

SRC = 'x/word/media/image1.png'
UP = 4                      # 上采样倍数（亚像素边缘）
img0 = cv2.imread(SRC)
H0, W0 = img0.shape[:2]
img = cv2.resize(img0, (W0 * UP, H0 * UP), interpolation=cv2.INTER_CUBIC)

FIELD_W_MM, FIELD_H_MM = 4000.0, 4400.0
SX = FIELD_W_MM / W0        # mm per 原像素
SY = FIELD_H_MM / H0

# ---- 标记点圆心（原图坐标）----
MARKERS = {1: (371.0, 295.1), 2: (429.4, 154.9), 3: (324.3, 120.0), 4: (242.5, 59.8),
           5: (172.8, 119.9), 6: (120.5, 248.1), 7: (237.5, 394.3), 8: (429.4, 412.3)}
CIRC_R = 11.0

# ---- 掩码 ----
def masks(im):
    b, g, r = im[:, :, 0].astype(int), im[:, :, 1].astype(int), im[:, :, 2].astype(int)
    mx = np.maximum(np.maximum(b, g), r); mn = np.minimum(np.minimum(b, g), r); sat = mx - mn
    m = {}
    m['black'] = (mx < 90)
    m['cone'] = (b > 120) & (r < 80) & (g < 100) & (mx < 200)
    m['cyan'] = (g > 165) & (b > 175) & (r < 100)
    m['white'] = (mn >= 230)
    m['blue'] = (b > 175) & (r < 70) & (g < 165) & ~m['cone']
    m['light'] = (mn >= 145) & (mx <= 246) & (sat <= 75)
    return m

mm = masks(img)
# 圆心盘（原图坐标 -> 上采样坐标）
disk = np.zeros((H0 * UP, W0 * UP), np.uint8)
for c in MARKERS.values():
    cv2.circle(disk, (int(c[0] * UP), int(c[1] * UP)), int((CIRC_R + 3) * UP), 255, -1)
light_thin = (mm['light'] & (disk == 0)).astype(np.uint8)
light_thin = cv2.morphologyEx(light_thin, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(light_thin, 8)
keep = np.zeros_like(light_thin)
for i in range(1, n):
    if st[i][4] >= 12 * UP * UP // 16:      # 去掉极小噪点
        keep[lab == i] = 1
light_thin = keep

# 需要从底图抹掉的：圆盘 + 浅色细线
inp_mask = ((disk > 0) | (light_thin > 0)).astype(np.uint8) * 255
inp_mask = cv2.dilate(inp_mask, np.ones((3 * UP // 2, 3 * UP // 2), np.uint8))
clean = cv2.inpaint(img, inp_mask, 5, cv2.INPAINT_TELEA)
cv2.imwrite('_clean.png', clean)

mc = masks(clean)


def contours_to_path(mask, eps):
    m = (mask.astype(np.uint8)) * 255
    cnts, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    d = []
    for c in cnts:
        if cv2.contourArea(c) < 8:
            continue
        ap = cv2.approxPolyDP(c, eps, True).reshape(-1, 2)
        if len(ap) < 3:
            continue
        pts = ap / UP
        seg = 'M%.2f %.2f' % (pts[0][0], pts[0][1])
        for p in pts[1:]:
            seg += 'L%.2f %.2f' % (p[0], p[1])
        d.append(seg + 'Z')
    return ''.join(d)


PAL = {'blue': '#0070D0', 'white': '#F8F8F8', 'cyan': '#00C0D0',
       'cone': '#0030A8', 'black': '#111111', 'light': '#B9D9E2'}
EPS = 3.0

paths = {k: contours_to_path(mc[k], EPS) for k in ['white', 'cyan', 'cone', 'black']}
paths['light'] = contours_to_path(light_thin > 0, EPS)

meta = {'W0': W0, 'H0': H0, 'SX': SX, 'SY': SY,
        'markers': MARKERS, 'circ_r': CIRC_R,
        'path_len': {k: len(v) for k, v in paths.items()}}
json.dump(meta, open('_meta.json', 'w'), indent=1)
np.save('_paths.npy', np.array([paths], dtype=object), allow_pickle=True)
print({k: len(v) for k, v in paths.items()})
print('mm/px  sx=%.4f  sy=%.4f' % (SX, SY))
