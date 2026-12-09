# -*- coding: utf-8 -*-
"""生成 SVG（1:1 真实尺寸）+ HTML 预览"""
import json, numpy as np

V = json.load(open('_vec.json'))
paths, W0, H0 = V['paths'], V['W0'], V['H0']
MARKERS = {int(k): v for k, v in V['markers'].items()}
R = V['circ_r']
FW, FH = 4000.0, 4400.0
SX, SY = FW / W0, FH / H0
FILL = {'white': '#F8F8F8', 'cyan': '#00C0D0', 'cone': '#0030A8',
        'light': '#B9D9E2', 'black': '#111111'}
ORDER = [('white', 'road'), ('cyan', 'garage'), ('cone', 'cones'),
         ('light', 'guide-lines'), ('black', 'lane-lines')]


def svg_body(with_dims=False):
    o = []
    o.append('<rect x="0" y="0" width="%g" height="%g" fill="#0070D0"/>' % (FW, FH))
    o.append('<g id="artwork" transform="scale(%.6f,%.6f)">' % (SX, SY))
    for k, gid in ORDER:
        if paths.get(k):
            o.append('<path id="%s" fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="%.2f" '
                     'stroke-linejoin="round" d="%s"/>' % (gid, FILL[k], FILL[k], 0.55, paths[k]))
    o.append('</g>')
    o.append('<g id="markers">')
    for n, (cx, cy) in sorted(MARKERS.items()):
        X, Y = cx * SX, cy * SY
        o.append('<circle cx="%.1f" cy="%.1f" r="%.1f" fill="#B8E0E0" stroke="#6E7A7C" stroke-width="%.1f"/>'
                 % (X, Y, R * SX, 1.7 * SX))
        o.append('<text x="%.1f" y="%.1f" font-family="Arial,Helvetica,sans-serif" font-size="%.1f" '
                 'font-weight="bold" fill="#33424A" text-anchor="middle" dominant-baseline="central">%d</text>'
                 % (X, Y + 0.5, 14.5 * SX, n))
    o.append('</g>')
    return '\n'.join(o)


def write_svg(fn, w_mm, h_mm, extra_head='', extra_body=''):
    s = ('<?xml version="1.0" encoding="UTF-8"?>\n'
         '<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
         'width="%gmm" height="%gmm" viewBox="0 0 %g %g">\n'
         '<title>智能安全赛-智能驾驶赛 赛道平面图</title>\n'
         '<desc>场地 长4.4m x 宽4.0m；矢量图 1:1，单位 mm</desc>\n%s'
         '<g id="artwork">%s</g>\n%s</svg>\n') % (w_mm, h_mm, FW, FH, extra_head, svg_body(), extra_body)
    open(fn, 'w', encoding='utf-8').write(s)
    return len(s)


n = write_svg('赛道矢量图_1比1.svg', FW, FH)
print('1:1 svg bytes', n)
open('_preview.html', 'w', encoding='utf-8').write(
    '<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#fff}'
    'svg{width:900px;height:auto;display:block}</style>'
    + open('赛道矢量图_1比1.svg', encoding='utf-8').read().split('?>', 1)[1])
print('preview html ok')
