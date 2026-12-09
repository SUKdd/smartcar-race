# -*- coding: utf-8 -*-
"""把 1:1 原画版的两处「线头」原样换成几何重建版的几何：
   ① 左上角：左侧竖线（含其上方转角弧的下段）  x 400~540 , y 1000~1560
   ② 车库口：斜线末端（钩）                  x 3040~3200, y 2165~2240
   做法：在两处开窗，窗内用几何版的 black 图层、窗外用圆滑版3 的图层（clip-path 互补），
   窗内几何与几何版逐像素一致；接缝取在两版中心线重合处（①y=1000 Δ0.1mm；②y=2165 Δ0.1mm）。
"""
import re, os
D = os.path.dirname(os.path.abspath(__file__))
DEL = r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/智能驾驶赛_赛道矢量图"
SRC = os.path.join(D, '赛道矢量图_圆滑版3_1比1_4000x4400mm.svg')
GEO = os.path.join(DEL, '赛道矢量图_几何版_1比1_4000x4400mm.svg')

W1 = (400.0, 1000.0, 540.0, 1560.0)
W2 = (3040.0, 2165.0, 3200.0, 2240.0)

geosvg = open(GEO, encoding='utf-8').read()
m = re.search(r'<g id="artwork">.*</g>\s*</svg>', geosvg, re.S)
assert m, '几何版 artwork 未找到'
geo_art = m.group(0)[:m.group(0).rfind('</svg>')].strip()
geo_black = geo_art
for _t in ('artwork', 'guide', 'markers', 'white', 'cyan', 'cone', 'black'):
    geo_black = geo_black.replace('id="%s"' % _t, 'id="geo_%s"' % _t, 1)

s = open(SRC, encoding='utf-8').read()
win = ' '.join('M%g %gL%g %gL%g %gL%g %gZ' % (a, b, c, b, c, d, a, d) for (a, b, c, d) in (W1, W2))
defs = ('<defs>'
        '<clipPath id="geoPatchIn"><path clip-rule="evenodd" d="%s"/></clipPath>'
        '<clipPath id="geoPatchOut"><path clip-rule="evenodd" '
        'd="M0 0H4000V4400H0Z %s"/></clipPath>'
        '</defs>') % (win, win)
# 背景不裁剪；artwork 组裁到「窗外的补集」
s = s.replace('<g id="artwork">', '<g id="artwork" clip-path="url(#geoPatchOut)">', 1)
s = s.replace('<rect x="0" y="0" width="4000" height="4400" fill="#0070D0"/>',
              '<rect x="0" y="0" width="4000" height="4400" fill="#0070D0"/>\n' + defs, 1)
patch = ('<!-- 以下两组为「线头回溯」：窗内几何取自几何重建版，与几何版逐像素一致 -->\n'
         '<g id="geo_patch" clip-path="url(#geoPatchIn)">%s</g>\n' % geo_black)
s = s.replace('</svg>', patch + '</svg>')
s = s.replace('（等宽·圆滑版3 1:1）', '（等宽·圆滑版3 1:1，线头回溯几何版）')
open(SRC, 'w', encoding='utf-8').write(s)
print('patched ->', SRC, len(s))

# 生成两个 HTML（供 Edge 出 PDF / 截图）
body = s.split('?>', 1)[1]
open(os.path.join(D, '_g_pdf1to1.html'), 'w', encoding='utf-8').write(
    '<!doctype html><meta charset="utf-8"><style>@page{size:4000mm 4400mm;margin:0}'
    'html,body{margin:0;padding:0;background:#fff}svg{width:4000mm;height:4400mm;display:block}</style>' + body)
open(os.path.join(D, '_g_prev3.html'), 'w', encoding='utf-8').write(
    '<!doctype html><meta charset="utf-8"><style>html,body{margin:0;padding:0;background:#fff}'
    'svg{width:2000px;height:2200px;display:block}</style>' + body)
print('html ok')
