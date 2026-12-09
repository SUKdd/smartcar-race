# -*- coding: utf-8 -*-
"""生成 SVG（真实尺寸 mm）+ 掩码合成预览图"""
import numpy as np, cv2, json

meta = json.load(open('_meta.json'))
paths = np.load('_paths.npy', allow_pickle=True)[0]
W0, H0 = meta['W0'], meta['H0']
SX, SY = meta['SX'], meta['SY']
MARKERS = {int(k): v for k, v in meta['markers'].items()}
R = meta['circ_r']

FW, FH = 4000.0, 4400.0
HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
        'width="%gmm" height="%gmm" viewBox="0 0 %g %g">\n' % (FW, FH, FW, FH))
out = [HEAD]
out.append('<title>智能安全赛—智能驾驶赛 赛道平面图 (1:1, 4000mm x 4400mm)</title>\n')
out.append('<desc>依据赛事规程示意图矢量化；场地 长4.4m x 宽4.0m。单位: mm</desc>\n')
out.append('<g id="layer-bg" fill="#0070D0"><rect x="0" y="0" width="%g" height="%g"/></g>\n' % (FW, FH))
order = [('white', 'layer-road'), ('cyan', 'layer-garage'), ('cone', 'layer-cone'),
         ('light', 'layer-guide'), ('black', 'layer-lines')]
for key, gid in order:
    if paths[key]:
        out.append('<g id="%s" fill-rule="evenodd"><path fill="%s" d="%s"/></g>\n'
                   % (gid, {'white': '#F8F8F8', 'cyan': '#00C0D0', 'cone': '#0030A8',
                            'light': '#B9D9E2', 'black': '#111111'}[key], paths[key]))
# 标记点
out.append('<g id="layer-markers">\n')
for n, (cx, cy) in sorted(MARKERS.items()):
    X, Y = cx * SX, cy * SY
    out.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#B8E0E0" stroke="#6E7A7C" stroke-width="%.1f"/>\n'
               % (X, Y, R * SX, 1.6 * SX))
    out.append('<text x="%.1f" y="%.1f" font-family="Arial,Helvetica,sans-serif" font-size="%.1f" '
               'font-weight="bold" fill="#3A474C" text-anchor="middle" dominant-baseline="central">%d</text>\n'
               % (X, Y + 0.5, 13.5 * SX, n))
out.append('</g>\n')
out.append('</svg>\n')
svg = ''.join(out)
open('赛道矢量图.svg', 'w', encoding='utf-8').write(svg)
print('svg bytes', len(svg))

# ---- 预览图（由掩码直接合成，验证分类是否正确）----
col = {'blue': (208, 112, 0), 'white': (248, 248, 248), 'cyan': (208, 192, 0),
       'cone': (168, 48, 0), 'black': (17, 17, 17), 'light': (226, 217, 185)}
UP = 4
img = cv2.imread('x/word/media/image1.png')
img = cv2.resize(img, (W0 * UP, H0 * UP), interpolation=cv2.INTER_CUBIC)
b, g, r = img[:, :, 0].astype(int), img[:, :, 1].astype(int), img[:, :, 2].astype(int)
mx = np.maximum(np.maximum(b, g), r); mn = np.minimum(np.minimum(b, g), r); sat = mx - mn
M = {}
M['black'] = (mx < 90)
M['cone'] = (b > 120) & (r < 80) & (g < 100) & (mx < 200)
M['cyan'] = (g > 165) & (b > 175) & (r < 100)
M['white'] = (mn >= 230)
M['blue'] = (b > 175) & (r < 70) & (g < 165) & ~M['cone']
M['light'] = (mn >= 145) & (mx <= 246) & (sat <= 75)
canvas = np.zeros((H0 * UP, W0 * UP, 3), np.uint8)
canvas[:] = col['blue']
for k in ['white', 'cyan', 'cone', 'light', 'black']:
    canvas[M[k]] = col[k]
canvas = cv2.resize(canvas, (W0, H0), interpolation=cv2.INTER_AREA)
orig = cv2.imread('x/word/media/image1.png')
side = np.hstack([orig, np.full((H0, 8, 3), 255, np.uint8), canvas])
side = cv2.resize(side, (side.shape[1] * 2, side.shape[0] * 2), interpolation=cv2.INTER_NEAREST)
cv2.imwrite('_check.png', side)
print('check ok')
