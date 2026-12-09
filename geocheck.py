# -*- coding: utf-8 -*-
"""几何版预览：生成 SVG + HTML，便于 Edge 截图检查"""
import json, numpy as np

P = json.load(open('_geo_paths.json'))
W0, H0 = 483, 528
SX, SY = 4000.0 / W0, 4400.0 / H0
FILL = {'white': '#F8F8F8', 'cyan': '#00C0D0', 'cone': '#0030A8', 'black': '#111111'}
ORDER = ['white', 'cyan', 'cone', 'black']
MK = {1: (371.0, 295.1), 2: (429.4, 154.9), 3: (324.3, 120.0), 4: (242.5, 59.8),
      5: (172.8, 119.9), 6: (120.5, 248.1), 7: (237.5, 394.3), 8: (429.4, 412.3)}
R = 11.0

o = ['<rect x="0" y="0" width="4000" height="4400" fill="#0070D0"/>']
for k in ORDER:
    if P.get(k):
        o.append('<path fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="4.6" '
                 'stroke-linejoin="round" d="%s"/>' % (FILL[k], FILL[k], P[k]))
o.append('<g>')
for n, (cx, cy) in sorted(MK.items()):
    X, Y = cx * SX, cy * SY
    o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#B8E0E0" stroke="#6E7A7C" stroke-width="14"/>'
             % (X, Y, R * SX))
    o.append('<text x="%.1f" y="%.1f" font-family="Arial" font-size="120" font-weight="bold" '
             'fill="#33424A" text-anchor="middle" dominant-baseline="central">%d</text>' % (X, Y, n))
o.append('</g>')
svg = ('<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
       'width="4000mm" height="4400mm" viewBox="0 0 4000 4400">\n' + '\n'.join(o) + '\n</svg>\n')
open('_geo.svg', 'w', encoding='utf-8').write(svg)
open('_geo.html', 'w', encoding='utf-8').write(
    '<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#fff}'
    'svg{width:1000px;height:auto;display:block}</style>' + svg.split('?>', 1)[1])
print('ok', len(svg))
