# -*- coding: utf-8 -*-
"""核心矢量化：严格掩码 + 最近邻补全 -> 无缝隙分区 -> 轮廓路径"""
import numpy as np, cv2, json

SRC = 'x/word/media/image1.png'
UP = 4
img0 = cv2.imread(SRC)
H0, W0 = img0.shape[:2]
img = cv2.resize(img0, (W0 * UP, H0 * UP), interpolation=cv2.INTER_CUBIC)

MARKERS = {1: (371.0, 295.1), 2: (429.4, 154.9), 3: (324.3, 120.0), 4: (242.5, 59.8),
           5: (172.8, 119.9), 6: (120.5, 248.1), 7: (237.5, 394.3), 8: (429.4, 412.3)}
CIRC_R = 11.0
CLASSES = ['black', 'cone', 'cyan', 'white', 'blue']
COL = {'blue': (208, 112, 0), 'white': (248, 248, 248), 'cyan': (208, 192, 0),
       'cone': (168, 48, 0), 'black': (17, 17, 17), 'light': (226, 217, 185)}


def classify(im):
    b, g, r = im[:, :, 0].astype(int), im[:, :, 1].astype(int), im[:, :, 2].astype(int)
    mx = np.maximum(np.maximum(b, g), r); mn = np.minimum(np.minimum(b, g), r); sat = mx - mn
    L = np.zeros(im.shape[:2], np.uint8)
    m = (mx < 90); L[m] = 1                                        # black
    m = (b > 120) & (r < 80) & (g < 100) & (mx < 200) & (L == 0); L[m] = 2   # cone
    m = (g > 165) & (b > 175) & (r < 100) & (L == 0); L[m] = 3     # cyan
    m = (mn >= 230) & (L == 0); L[m] = 4                           # white
    m = (b > 175) & (r < 70) & (g < 165) & (L == 0); L[m] = 5      # blue
    return L


L = classify(img)
# --- 最近邻补全：未分类像素归到几何上最近的已分类像素 ---
holes = ((L == 0).astype(np.uint8)) * 255
nlab, comp = cv2.connectedComponents((L > 0).astype(np.uint8), 8)
comp_class = np.zeros(nlab, np.int32)
for i in range(1, nlab):
    vals, cnt = np.unique(L[comp == i], return_counts=True)
    comp_class[i] = vals[np.argmax(cnt)]
dist, lab = cv2.distanceTransformWithLabels(holes, cv2.DIST_L2, 5,
                                            labelType=cv2.DIST_LABEL_CCOMP)
Lf = L.copy()
need = (L == 0)
Lf[need] = comp_class[lab[need]]
Lf[need] = comp_class[lab[need]]

# --- 抹掉标记点圆盘（含数字），用外圈多数类回填 ---
disk_all = np.zeros((H0 * UP, W0 * UP), np.uint8)
for c in MARKERS.values():
    cv2.circle(disk_all, (int(c[0] * UP), int(c[1] * UP)), int((CIRC_R + 2.5) * UP), 255, -1)
ring = cv2.dilate(disk_all, np.ones((9 * UP, 9 * UP), np.uint8)) & ~disk_all
for i, k in enumerate(CLASSES, 1):
    pass
fill_cls = Lf[ring > 0]
vals, cnt = np.unique(fill_cls, return_counts=True)
# 逐个圆单独回填
for c in MARKERS.values():
    one = np.zeros((H0 * UP, W0 * UP), np.uint8)
    cv2.circle(one, (int(c[0] * UP), int(c[1] * UP)), int((CIRC_R + 2.5) * UP), 255, -1)
    rr = cv2.dilate(one, np.ones((9 * UP, 9 * UP), np.uint8)) & ~one
    v, n = np.unique(Lf[rr > 0], return_counts=True)
    Lf[one > 0] = v[np.argmax(n)]

np.save('_L.npy', Lf)
print('未分类像素数(补全前):', int(need.sum()), ' 占比 %.3f%%' % (100 * need.mean()))
for i, k in enumerate(CLASSES, 1):
    print('  %-6s %6.2f%%' % (k, 100 * (Lf == i).mean()))

# 预览
canvas = np.zeros((H0 * UP, W0 * UP, 3), np.uint8)
for i, k in enumerate(CLASSES, 1):
    canvas[Lf == i] = COL[k]
cv2.imwrite('_filled.png', cv2.resize(canvas, (W0, H0), interpolation=cv2.INTER_AREA))

# --- 浅色细线层（虚线轨迹/箭头）：用 clean 图 + 圆盘剔除 ---
disk = np.zeros((H0 * UP, W0 * UP), np.uint8)
for c in MARKERS.values():
    cv2.circle(disk, (int(c[0] * UP), int(c[1] * UP)), int((CIRC_R + 3) * UP), 255, -1)
b, g, r = img[:, :, 0].astype(int), img[:, :, 1].astype(int), img[:, :, 2].astype(int)
mx = np.maximum(np.maximum(b, g), r); mn = np.minimum(np.minimum(b, g), r); sat = mx - mn
light = ((mn >= 145) & (mx <= 246) & (sat <= 75) & (disk == 0)).astype(np.uint8)
light = cv2.morphologyEx(light, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
n, lb, st, _ = cv2.connectedComponentsWithStats(light, 8)
keep = np.zeros_like(light)
for i in range(1, n):
    if st[i][4] >= 3 * UP * UP:
        keep[lb == i] = 1
np.save('_light.npy', keep)
print('浅色细线像素', int(keep.sum()))

# --- 轮廓 ---
def contours_to_path(mask, eps):
    m = (mask.astype(np.uint8)) * 255
    cnts, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    d = []
    for c in cnts:
        if abs(cv2.contourArea(c)) < 8:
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


EPS = 2.6
paths = {}
for i, k in enumerate(CLASSES, 1):
    if k == 'blue':
        continue
    paths[k] = contours_to_path(Lf == i, EPS)
paths['light'] = contours_to_path(keep > 0, EPS)
json.dump({'paths': paths, 'W0': W0, 'H0': H0, 'markers': MARKERS, 'circ_r': CIRC_R},
          open('_vec.json', 'w'))
print({k: len(v) for k, v in paths.items()})
