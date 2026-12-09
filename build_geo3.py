# -*- coding: utf-8 -*-
"""几何重建版出图：直线吸平直 + 圆弧拟合 + 引导线点阵拟合平滑曲线 + 箭头重画
注意：_geo_paths.json / _geo_paths_10.json 里的坐标已经是毫米，不要再套 scale 组。"""
import json, numpy as np
from guide import extract, chains, arrows_parametric

W0, H0 = 483, 528
FW, FH = 4000.0, 4400.0
SX, SY = FW / W0, FH / H0
MK = {1: (371.0, 295.1), 2: (429.4, 154.9), 3: (324.3, 120.0), 4: (242.5, 59.8),
      5: (172.8, 119.9), 6: (120.5, 248.1), 7: (237.5, 394.3), 8: (429.4, 412.3)}
R = 11.0
MK_MM = {1: (3072, 2459), 2: (3556, 1291), 3: (2686, 1000), 4: (2008, 498),
         5: (1431, 999), 6: (998, 2068), 7: (1967, 3286), 8: (3556, 3436)}
FILL = {'white': '#F8F8F8', 'cyan': '#00C0D0', 'cone': '#0030A8', 'black': '#111111'}
ORDER = ['white', 'cyan', 'cone', 'black']

PREFIX = '赛道矢量图_圆滑版3'
GP = {'': json.load(open('_geo_paths.json')), '_10': json.load(open('_geo_paths_10.json'))}
_img, _m, _lab, _dots, _arrows = extract()
CHAINS = chains(_dots)
ARROWS = arrows_parametric(_arrows)


def catmull(P):
    P = [tuple(p) for p in P]
    pts = [P[0]] + P + [P[-1]]
    d = 'M%.2f %.2f' % P[0]
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = (np.array(pts[i - 1]), np.array(pts[i]),
                          np.array(pts[i + 1]), np.array(pts[i + 2]))
        c1 = p1 + (p2 - p0) / 6.0
        c2 = p2 - (p3 - p1) / 6.0
        d += 'C%.2f %.2f %.2f %.2f %.2f %.2f' % (c1[0], c1[1], c2[0], c2[1], p2[0], p2[1])
    return d


def guide_svg(f):
    """f=1 -> 1:1(mm)；f=0.1 -> 1:10。点阵与箭头坐标按 SX*f, SY*f 换算成毫米。"""
    kx, ky = SX * f, SY * f
    wdot = 2.9 * kx
    wgap = 5.1 * kx
    o = ['<g id="guide">']
    for c in CHAINS:
        d = catmull(np.asarray(c) * np.array([kx, ky]))
        o.append('<path fill="none" stroke="#B9D9E2" stroke-width="%.2f" stroke-linecap="round" '
                 'stroke-dasharray="0.01 %.2f" d="%s"/>' % (wdot, wgap, d))
    for (T, e1, e2) in ARROWS:
        T = np.asarray(T) * np.array([kx, ky])
        for e in (e1, e2):
            e = np.asarray(e) * np.array([kx, ky])
            o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#B9D9E2" '
                     'stroke-width="%.2f" stroke-linecap="round"/>' % (T[0], T[1], e[0], e[1], wdot))
    o.append('</g>')
    return ''.join(o)


def artwork(tag, f):
    """各层已是「按目标比例算好的毫米 SVG 片段」，直接插入，不再套 transform。"""
    kx = SX * f
    o = []
    for k in ORDER:
        if GP[tag].get(k):
            o.append('<g id="%s">%s</g>' % (k, GP[tag][k]))
    o.append(guide_svg(f))
    o.append('<g id="markers">')
    for n, (cx, cy) in sorted(MK.items()):
        o.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="#B8E0E0" stroke="#6E7A7C" '
                 'stroke-width="%.2f"/>' % (cx * kx, cy * SX * f, R * kx, max(1.6 * kx, 0.35)))
        o.append('<text x="%.2f" y="%.2f" font-family="Arial,Helvetica,sans-serif" font-size="%.2f" '
                 'font-weight="bold" fill="#33424A" text-anchor="middle" dominant-baseline="central">%d</text>'
                 % (cx * kx, cy * SX * f, 14.5 * kx, n))
    o.append('</g>')
    return ''.join(o)


def page_svg(w, h, extra, body):
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<svg xmlns="http://www.w3.org/2000/svg" version="1.1" width="%gmm" height="%gmm" '
            'viewBox="0 0 %g %g">\n%s\n%s\n</svg>\n') % (w, h, w, h, extra, body)


# ===== 1) 1:1 =====
body1 = ('<rect x="0" y="0" width="%g" height="%g" fill="#0070D0"/>\n' % (FW, FH)
         + '<g id="artwork">' + artwork('', 1.0) + '</g>')
open(PREFIX + '_1比1_4000x4400mm.svg', 'w', encoding='utf-8').write(page_svg(
    FW, FH, '<title>智能安全赛-智能驾驶赛 赛道平面图（等宽·圆滑版3 1:1）</title>'
            '<desc>场地 长4400mm x 宽4000mm；单位 mm</desc>', body1))

# ===== 2) A1 标注版 (594x841, 图 1:10) =====
SW_, SH_, K = 594.0, 841.0, 0.1
AW, AH = FW * K, FH * K
AX, AY = 97.0, 92.0
G = ['<rect x="0" y="0" width="%g" height="%g" fill="#FFFFFF"/>' % (SW_, SH_),
     '<rect x="10" y="10" width="%g" height="%g" fill="none" stroke="#222" stroke-width="0.9"/>' % (SW_ - 20, SH_ - 20),
     '<rect x="14" y="14" width="%g" height="%g" fill="none" stroke="#222" stroke-width="0.3"/>' % (SW_ - 28, SH_ - 28),
     '<text x="22" y="42" font-family="Microsoft YaHei,Arial,sans-serif" font-size="14" font-weight="bold" fill="#111">'
     '智能安全赛—智能驾驶赛　赛道平面图</text>',
     '<text x="22" y="58" font-family="Microsoft YaHei,Arial,sans-serif" font-size="8" fill="#333">'
     '场地尺寸：长 4400 mm（纵向）× 宽 4000 mm（横向）　图比例 1:10　单位 mm　'
     '坐标原点＝图纸左上角（X 向右、Y 向下）</text>',
     '<g transform="translate(%.2f,%.2f)">%s</g>' % (AX, AY, artwork('_10', K))]
G.append('<rect x="%.2f" y="%.2f" width="%g" height="%g" fill="none" stroke="#888" stroke-width="0.25" '
         'stroke-dasharray="2 1.6"/>' % (AX, AY, AW, AH))
X0, Y0, X1, Y1 = AX, AY, AX + AW, AY + AH


def dh(x0, x1, y, txt, fs=7.5):
    o = ['<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#C00" stroke-width="0.35"/>' % (x0, y, x1, y)]
    for xx in (x0, x1):
        o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#C00" stroke-width="0.3"/>' % (xx, y - 2.6, xx, y + 2.6))
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#C00"/>' % (x0, y, x0 + 3, y - 1.3, x0 + 3, y + 1.3))
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#C00"/>' % (x1, y, x1 - 3, y - 1.3, x1 - 3, y + 1.3))
    o.append('<text x="%.2f" y="%.2f" font-family="Arial,sans-serif" font-size="%.1f" fill="#C00" text-anchor="middle">%s</text>'
             % ((x0 + x1) / 2, y - 2.4, fs, txt))
    return ''.join(o)


def dv(y0, y1, x, txt, fs=7.5):
    o = ['<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#C00" stroke-width="0.35"/>' % (x, y0, x, y1)]
    for yy in (y0, y1):
        o.append('<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#C00" stroke-width="0.3"/>' % (x - 2.6, yy, x + 2.6, yy))
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#C00"/>' % (x, y0, x - 1.3, y0 + 3, x + 1.3, y0 + 3))
    o.append('<polygon points="%.2f,%.2f %.2f,%.2f %.2f,%.2f" fill="#C00"/>' % (x, y1, x - 1.3, y1 - 3, x + 1.3, y1 - 3))
    o.append('<text x="%.2f" y="%.2f" font-family="Arial,sans-serif" font-size="%.1f" fill="#C00" text-anchor="middle" '
             'transform="rotate(-90 %.2f %.2f)">%s</text>' % (x - 2.6, (y0 + y1) / 2, fs, x - 2.6, (y0 + y1) / 2, txt))
    return ''.join(o)


def P(px, py):
    return AX + px * SX * K, AY + py * SY * K


def leader(px1, py1, tx, ty, txt, anchor='start', fs=7):
    x1, y1 = P(px1, py1)
    o = ['<line x1="%.2f" y1="%.2f" x2="%.2f" y2="%.2f" stroke="#0A6" stroke-width="0.3"/>' % (x1, y1, tx, ty),
         '<circle cx="%.2f" cy="%.2f" r="1.0" fill="#0A6"/>' % (x1, y1),
         '<text x="%.2f" y="%.2f" font-family="Microsoft YaHei,Arial,sans-serif" font-size="%.1f" fill="#046" '
         'text-anchor="%s" dominant-baseline="central">%s</text>' % (tx + (2 if anchor == 'start' else -2), ty, fs, anchor, txt)]
    return ''.join(o)


G.append(dh(X0, X1, Y1 + 40, '4000　（宽 4.0 m）'))
G.append(dv(Y0, Y1, X1 + 34, '4400　（长 4.4 m）'))
G.append(dh(P(27, 0)[0], P(85, 0)[0], Y0 - 16, '路面带宽 ≈490'))
G.append(dh(P(85, 247)[0], P(151, 247)[0], AY + 288 * K * SY, '环岛 φ≈545'))
G.append(dv(P(0, 263)[1], P(0, 337)[1], X0 - 26, '车库深 620'))
G.append(dh(P(341, 0)[0], P(400, 0)[0], AY + 345 * K * SY, '480'))
G.append(dh(P(406, 0)[0], P(451, 0)[0], AY + 436 * K * SY, '373'))
G.append(leader(371, 300, X1 + 18, Y0 + 150, '车库（倒车入库）'))
G.append(leader(370, 200, X1 + 18, Y0 + 185, '入库引导线（青色）'))
G.append(leader(118, 247, X0 - 34, Y0 + 150, '环岛（绕行一圈）', 'end'))
G.append(leader(241, 100, X1 + 18, Y0 + 40, '避障区（3 个锥桶）'))
G.append(leader(429, 384, X1 + 18, Y1 - 96, '人行横道（停车 3 s）'))
G.append(leader(238, 394, X0 + 205, Y1 + 16, 'S 弯'))
G.append(leader(371, 295, X1 + 18, Y0 + 92, '标记点 1~8（行驶顺序）'))

TX, TY, rh, cw = 22.0, 592.0, 8.6, [24, 38, 38]
G.append('<text x="%.1f" y="%.1f" font-family="Microsoft YaHei,Arial,sans-serif" font-size="8.5" font-weight="bold" '
         'fill="#111">标记点坐标（原点＝左上角，mm）</text>' % (TX, TY - 7))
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

NX, NY = 170.0, 590.0
notes = [('说明：', True),
         ('1. 场地总尺寸 4000 mm（横向）× 4400 mm（纵向）；蓝色为场地底面，白色为赛道（路面）。', False),
         ('2. 本版直线水平/垂直、曲线为单一圆弧且与直线相切、环岛为正圆、线条等宽；内部几何量自示意图，', False),
         ('　 供厂家定制打印参考，如需精确到毫米请与组委会确认。', False),
         ('3. 实物道具：挡板 500（高）× 400（宽）mm × 3 块；锥桶 φ78 mm × 高 80 mm × 3 个。', False),
         ('4. 车库：开口矩形 ≈480 mm（宽）× 620 mm（深）；青色斜带为入库引导线。', False),
         ('5. 人行横道：6 条黑条，总宽 373 mm × 深 183 mm，条宽 33 mm、间距 58 mm。', False),
         ('6. 行驶顺序 1→2→3→4→5→6→7→8，共绕行 2 圈；3–5 区避障，6 处绕环岛一圈，8 处人行道停车 3 s。', False),
         ('7. 浅蓝虚线为行驶引导轨迹（示意），如不需要打印可删去 guide 图层。', False)]
for i, (t, bold) in enumerate(notes):
    G.append('<text x="%.1f" y="%.1f" font-family="Microsoft YaHei,Arial,sans-serif" font-size="%.1f" '
             'font-weight="%s" fill="#222">%s</text>' % (NX, NY + i * 9.2, 8.0 if bold else 6.8, 'bold' if bold else 'normal', t))

BX, BY, BW, BH = 400.0, 756.0, 172.0, 66.0
G.append('<rect x="%.1f" y="%.1f" width="%g" height="%g" fill="none" stroke="#222" stroke-width="0.5"/>' % (BX, BY, BW, BH))
for k in range(1, 4):
    G.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222" stroke-width="0.3"/>' % (BX, BY + k * BH / 4, BX + BW, BY + k * BH / 4))
G.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#222" stroke-width="0.3"/>' % (BX + 44, BY, BX + 44, BY + BH))
for i, (k, v) in enumerate([('图名', '赛道平面图（等宽·圆滑版3）'), ('场地', '4000 × 4400 mm'), ('比例', '1 : 10（A1 幅面）'), ('单位', 'mm')]):
    yc = BY + i * BH / 4 + BH / 8
    G.append('<text x="%.1f" y="%.1f" font-family="Microsoft YaHei,Arial,sans-serif" font-size="6.6" fill="#111" '
             'dominant-baseline="central">%s</text>' % (BX + 3, yc, k))
    G.append('<text x="%.1f" y="%.1f" font-family="Microsoft YaHei,Arial,sans-serif" font-size="6.6" fill="#111" '
             'dominant-baseline="central">%s</text>' % (BX + 47, yc, v))

open(PREFIX + '_标注版_A1_1比10.svg', 'w', encoding='utf-8').write(page_svg(
    SW_, SH_, '<title>赛道平面图 等宽·圆滑版3 1:10（A1）</title>', '\n'.join(G)))


def html(svg_file, out, size_css, page=None):
    body = open(svg_file, encoding='utf-8').read().split('?>', 1)[1]
    pg = ('@page{size:%s;margin:0}' % page) if page else ''
    open(out, 'w', encoding='utf-8').write(
        '<!doctype html><meta charset="utf-8"><style>%s html,body{margin:0;padding:0;background:#fff}svg{%s}</style>%s'
        % (pg, size_css, body))


html(PREFIX + '_1比1_4000x4400mm.svg', '_g_p1to1.html', 'width:1200px;height:auto;display:block')
html(PREFIX + '_1比1_4000x4400mm.svg', '_g_prev3.html', 'width:2000px;height:2200px;display:block')
html(PREFIX + '_标注版_A1_1比10.svg', '_g_pa1.html', 'width:1188px;height:auto;display:block')
html(PREFIX + '_1比1_4000x4400mm.svg', '_g_pdf1to1.html', 'width:4000mm;height:4400mm;display:block', '4000mm 4400mm')
html(PREFIX + '_标注版_A1_1比10.svg', '_g_pdfa1.html', 'width:594mm;height:841mm;display:block', '594mm 841mm')
print('几何版 SVG/HTML 已生成')
