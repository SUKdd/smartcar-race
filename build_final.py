# -*- coding: utf-8 -*-
"""生成全部交付件：1:1 SVG / 1:1 PDF / A1 标注版 SVG+PDF / 高清预览 PNG"""
import json, numpy as np

V = json.load(open('_vec.json'))
paths, W0, H0 = V['paths'], V['W0'], V['H0']
MK = {int(k): v for k, v in V['markers'].items()}
R = V['circ_r']
FW, FH = 4000.0, 4400.0
SX, SY = FW / W0, FH / H0
FILL = {'white': '#F8F8F8', 'cyan': '#00C0D0', 'cone': '#0030A8',
        'light': '#B9D9E2', 'black': '#111111'}
ORDER = [('white', 'road'), ('cyan', 'garage'), ('cone', 'cones'),
         ('light', 'guide'), ('black', 'lanes')]
MK_MM = {1: (3072, 2459), 2: (3556, 1291), 3: (2686, 1000), 4: (2008, 498),
         5: (1431, 999), 6: (998, 2068), 7: (1967, 3286), 8: (3556, 3436)}


def artwork_group(kx, ky, stroke_px=0.55, ox=0.0, oy=0.0):
    """kx,ky = 每个原图像素对应多少 mm；坐标系统一用原图像素"""
    o = ['<g transform="translate(%.2f,%.2f) scale(%.6f,%.6f)">' % (ox, oy, kx, ky)]
    for k, gid in ORDER:
        if paths.get(k):
            o.append('<path id="%s" fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="%.3f" '
                     'stroke-linejoin="round" d="%s"/>' % (gid, FILL[k], FILL[k], stroke_px, paths[k]))
    o.append('<g id="markers">')
    for n, (cx, cy) in sorted(MK.items()):
        o.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#B8E0E0" stroke="#6E7A7C" '
                 'stroke-width="%.2f"/>' % (cx, cy, R, stroke_px * 1.7))
        o.append('<text x="%.2f" y="%.2f" font-family="Arial,Helvetica,sans-serif" font-size="14.5" '
                 'font-weight="bold" fill="#33424A" text-anchor="middle" dominant-baseline="central">%d</text>'
                 % (cx, cy, n))
    o.append('</g></g>')
    return ''.join(o)


def page_svg(w_mm, h_mm, extra, body):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="%gmm" height="%gmm" '
            'viewBox="0 0 %g %g">\n%s\n%s\n</svg>\n') % (w_mm, h_mm, w_mm, h_mm, extra, body)


# ========== 1) 1:1 纯图 ==========
body1 = ('<rect x="0" y="0" width="%g" height="%g" fill="#0070D0"/>\n' % (FW, FH)
         + artwork_group(SX, SY, 0.55))
open('赛道矢量图_1比1_4000x4400mm.svg', 'w', encoding='utf-8').write(page_svg(
    FW, FH,
    '<title>智能安全赛-智能驾驶赛 赛道平面图 1:1</title>\n'
    '<desc>场地 长4400mm x 宽4000mm；单位 mm；1:1 实际尺寸</desc>', body1))

# ========== 2) A1 标注版 ==========
SW_, SH_ = 594.0, 841.0
K = 0.1
AW, AH = FW * K, FH * K
AX, AY = 97.0, 92.0
G = []
G.append('<rect x="0" y="0" width="%g" height="%g" fill="#FFFFFF"/>' % (SW_, SH_))
G.append('<rect x="10" y="10" width="%g" height="%g" fill="none" stroke="#222" stroke-width="0.9"/>'
         % (SW_ - 20, SH_ - 20))
G.append('<rect x="14" y="14" width="%g" height="%g" fill="none" stroke="#222" stroke-width="0.3"/>'
         % (SW_ - 28, SH_ - 28))
G.append('<text x="22" y="42" font-family="Microsoft YaHei,Arial,sans-serif" font-size="14" '
         'font-weight="bold" fill="#111">智能安全赛—智能驾驶赛　赛道平面图</text>')
G.append('<text x="22" y="58" font-family="Microsoft YaHei,Arial,sans-serif" font-size="8" fill="#333">'
         '场地尺寸：长 4400 mm（纵向）× 宽 4000 mm（横向）　图比例 1:10　单位 mm　'
         '坐标原点＝图纸左上角（X 向右、Y 向下）</text>')
G.append(artwork_group(K * SX, K * SY, 0.55, AX, AY))
G.append('<rect x="%.2f" y="%.2f" width="%g" height="%g" fill="none" stroke="#888" '
         'stroke-width="0.25" stroke-dasharray="2 1.6"/>' % (AX, AY, AW, AH))
X0, Y0, X1, Y1 = AX, AY, AX + AW, AY + AH


def dh(x0, x1, y, txt, fs=7.5, up=True):
    o = ['<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#C00" stroke-width="0.35"/>' % (x0, y, x1, y)]
    for xx in (x0, x1):
        o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#C00" stroke-width="0.3"/>'
                 % (xx, y - 2.6, xx, y + 2.6))
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#C00"/>' % (x0, y, x0 + 3, y - 1.3, x0 + 3, y + 1.3))
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#C00"/>' % (x1, y, x1 - 3, y - 1.3, x1 - 3, y + 1.3))
    o.append('<text x="%.2f" y="%.2f" font-family="Arial,sans-serif" font-size="%.1f" fill="#C00" '
             'text-anchor="middle">%s</text>' % ((x0 + x1) / 2, y - 2.4 if up else y + fs + 0.6, fs, txt))
    return ''.join(o)


def dv(y0, y1, x, txt, fs=7.5):
    o = ['<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#C00" stroke-width="0.35"/>' % (x, y0, x, y1)]
    for yy in (y0, y1):
        o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#C00" stroke-width="0.3"/>'
                 % (x - 2.6, yy, x + 2.6, yy))
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#C00"/>' % (x, y0, x - 1.3, y0 + 3, x + 1.3, y0 + 3))
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#C00"/>' % (x, y1, x - 1.3, y1 - 3, x + 1.3, y1 - 3))
    o.append('<text x="%.2f" y="%.2f" font-family="Arial,sans-serif" font-size="%.1f" fill="#C00" '
             'text-anchor="middle" transform="rotate(-90 %.2f %.2f)">%s</text>'
             % (x - 2.6, (y0 + y1) / 2, fs, x - 2.6, (y0 + y1) / 2, txt))
    return ''.join(o)


def P(px, py):          # 原图像素 -> 图纸 mm
    return AX + px * K * SX, AY + py * K * SY


G.append(dh(X0, X1, Y1 + 40, '4000　（宽 4.0 m）'))
G.append(dv(Y0, Y1, X1 + 34, '4400　（长 4.4 m）'))
px = P(27, 0); py = P(83, 0)
G.append(dh(px[0], py[0], Y0 - 16, '路面带宽 ≈470'))
a = P(85, 247); b = P(151, 247)
G.append(dh(a[0], b[0], AY + 288 * K * SY, '环岛 φ≈545'))
G.append(dv(P(0, 155)[1], P(0, 410)[1], X0 - 26, '车库 1390'))
G.append(dh(P(341, 0)[0], P(400, 0)[0], AY + 421 * K * SY, '480'))
G.append(dh(P(406, 0)[0], P(451, 0)[0], AY + 436 * K * SY, '373'))


def leader(px1, py1, tx, ty, txt, anchor='start', fs=7):
    x1, y1 = P(px1, py1)
    o = ['<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#0A6" stroke-width="0.3"/>' % (x1, y1, tx, ty)]
    o.append('<circle cx="%.2f" cy="%.2f" r="1.0" fill="#0A6"/>' % (x1, y1))
    o.append('<text x="%.2f" y="%.2f" font-family="Microsoft YaHei,Arial,sans-serif" font-size="%.1f" '
             'fill="#046" text-anchor="%s" dominant-baseline="central">%s</text>'
             % (tx + (2 if anchor == 'start' else -2), ty, fs, anchor, txt))
    return ''.join(o)


G.append(leader(371, 300, X1 + 18, Y0 + 150, '车库（倒车入库）'))
G.append(leader(118, 247, X0 - 34, Y0 + 150, '环岛（绕行一圈）', 'end'))
G.append(leader(241, 100, X1 + 18, Y0 + 40, '避障区（3 个锥桶）'))
G.append(leader(429, 384, X1 + 18, Y1 - 96, '人行横道（停车 3 s）'))
G.append(leader(238, 394, X0 + 205, Y1 + 16, 'S 弯'))
G.append(leader(371, 295, X1 + 18, Y0 + 92, '标记点 1~8（行驶顺序）'))

# 标记点坐标表
TX, TY, rh, cw = 22.0, 592.0, 8.6, [24, 38, 38]
G.append('<text x="%.1f" y="%.1f" font-family="Microsoft YaHei,Arial,sans-serif" font-size="8.5" '
         'font-weight="bold" fill="#111">标记点坐标（原点＝图纸左上角，单位 mm）</text>' % (TX, TY - 7))
rows = [('编号', 'X', 'Y')] + [(str(n), str(MK_MM[n][0]), str(MK_MM[n][1])) for n in sorted(MK_MM)]
for i, rw in enumerate(rows):
    y = TY + i * rh
    cx = TX
    for j, c in enumerate(rw):
        G.append('<rect x="%.1f" y="%.1f" width="%g" height="%g" fill="%s" stroke="#7A8899" stroke-width="0.22"/>'
                 % (cx, y, cw[j], rh, '#E4EBF4' if i == 0 else '#FFF'))
        G.append('<text x="%.1f" y="%.1f" font-family="Arial,sans-serif" font-size="6.4" fill="#111" '
                 'text-anchor="middle" dominant-baseline="central"%s>%s</text>'
                 % (cx + cw[j] / 2, y + rh / 2, ' font-weight="bold"' if i == 0 else '', c))
        cx += cw[j]

# 说明
NX, NY = 170.0, 590.0
notes = [
    ('说明：', True),
    ('1. 场地总尺寸 4000 mm（横向）× 4400 mm（纵向）；蓝色为场地底面，白色为赛道（路面）。', False),
    ('2. 本图按赛事规程示意图 1:1 矢量复刻；内部几何（路面带宽、环岛、车库、人行横道等）均量自示意图，', False),
    ('　 供厂家定制打印参考，如需精确到毫米请与组委会确认。', False),
    ('3. 实物道具：挡板 500（高）× 400（宽）mm × 3 块；锥桶 φ78 mm × 高 80 mm × 3 个。', False),
    ('4. 人行横道：6 条黑条，总宽 373 mm × 深 175 mm，条宽 33 mm、间距 68 mm。', False),
    ('5. 行驶顺序 1→2→3→4→5→6→7→8，共绕行 2 圈；3–5 区避障，6 处绕环岛一圈，8 处人行道停车 3 s。', False),
    ('6. 完成第二圈后需倒车入库；触碰锥桶/挡板、压线等按规程加罚。', False),
]
for i, (t, bold) in enumerate(notes):
    G.append('<text x="%.1f" y="%.1f" font-family="Microsoft YaHei,Arial,sans-serif" font-size="%.1f" '
             'font-weight="%s" fill="#222">%s</text>'
             % (NX, NY + i * 9.2, 8.0 if bold else 6.8, 'bold' if bold else 'normal', t))

# 标题栏
BX, BY, BW, BH = 400.0, 756.0, 172.0, 66.0
G.append('<rect x="%.1f" y="%.1f" width="%g" height="%g" fill="none" stroke="#222" stroke-width="0.5"/>'
         % (BX, BY, BW, BH))
for k in range(1, 4):
    G.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222" stroke-width="0.3"/>'
             % (BX, BY + k * BH / 4, BX + BW, BY + k * BH / 4))
G.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222" stroke-width="0.3"/>'
         % (BX + 44, BY, BX + 44, BY + BH))
tb = [('图名', '赛道平面图（智能驾驶赛）'), ('场地', '4000 × 4400 mm'),
      ('比例', '1 : 10（A1 幅面）'), ('单位', 'mm')]
for i, (k, v) in enumerate(tb):
    yc = BY + i * BH / 4 + BH / 8
    G.append('<text x="%.1f" y="%.1f" font-family="Microsoft YaHei,Arial,sans-serif" font-size="6.6" '
             'fill="#111" dominant-baseline="central">%s</text>' % (BX + 3, yc, k))
    G.append('<text x="%.1f" y="%.1f" font-family="Microsoft YaHei,Arial,sans-serif" font-size="6.6" '
             'fill="#111" dominant-baseline="central">%s</text>' % (BX + 47, yc, v))

open('赛道矢量图_标注版_A1_1比10.svg', 'w', encoding='utf-8').write(page_svg(
    SW_, SH_, '<title>赛道平面图 标注版 1:10（A1）</title>', '\n'.join(G)))

# ========== 3) HTML（预览 + PDF 用） ==========
def html(svg_file, out, size_css, page=None):
    body = open(svg_file, encoding='utf-8').read().split('?>', 1)[1]
    pg = ('@page{size:%s;margin:0}' % page) if page else ''
    open(out, 'w', encoding='utf-8').write(
        '<!doctype html><meta charset="utf-8"><style>%s html,body{margin:0;padding:0;background:#fff}'
        'svg{%s}</style>%s' % (pg, size_css, body))


html('赛道矢量图_1比1_4000x4400mm.svg', '_p_1to1.html', 'width:1200px;height:auto;display:block')
html('赛道矢量图_标注版_A1_1比10.svg', '_p_a1.html', 'width:1188px;height:auto;display:block')
html('赛道矢量图_1比1_4000x4400mm.svg', '_pdf_1to1.html',
     'width:4000mm;height:4400mm;display:block', page='4000mm 4400mm')
html('赛道矢量图_标注版_A1_1比10.svg', '_pdf_a1.html',
     'width:594mm;height:841mm;display:block', page='594mm 841mm')
print('all svg/html written')
