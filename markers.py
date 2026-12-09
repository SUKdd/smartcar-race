# -*- coding: utf-8 -*-
"""裁剪各标记点区域并放大，拼成一张大图便于读数"""
import numpy as np, cv2

img = cv2.imread('x/word/media/image1.png')
cands = [(172.8,119.9),(188.5,120.8),(324.3,120.0),(429.4,154.9),(371.0,295.1),
         (237.5,394.3),(429.4,412.3),(120.5,248.1),(117.1,247.2),(242.5,59.8)]
R = 26; S = 8
tiles = []
for (cx, cy) in cands:
    x0, y0 = int(cx - R), int(cy - R)
    x0 = max(0, min(img.shape[1] - 2 * R, x0)); y0 = max(0, min(img.shape[0] - 2 * R, y0))
    t = img[y0:y0 + 2 * R, x0:x0 + 2 * R]
    t = cv2.resize(t, (2 * R * S, 2 * R * S), interpolation=cv2.INTER_NEAREST)
    cv2.putText(t, '%.0f,%.0f' % (cx, cy), (6, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 0, 255), 2)
    tiles.append(t)
rows = []
for i in range(0, len(tiles), 5):
    row = tiles[i:i + 5]
    while len(row) < 5:
        row.append(np.zeros_like(tiles[0]))
    rows.append(np.hstack(row))
out = np.vstack(rows)
cv2.imwrite('_markers.png', out)
print('ok', out.shape)
