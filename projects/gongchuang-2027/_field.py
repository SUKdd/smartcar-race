#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成太阳能电动车赛项训练场地矢量图。

坐标取自 2027 版命题表 2（单位 mm，原点左下角，X 沿 6000 长边）。
SVG 的 y 轴向下，故 svg_y = 2000 - table_y。

输出（场地/）：
  赛道_训练版_6000x2000mm.svg   带地名、初赛路径、段长，训练用
  赛道_纯场地_6000x2000mm.svg   仅红圆与边框，交喷绘店出图
  赛道_标注版_A2_1比20.svg       整体布局核对用
"""
import math
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "场地")
os.makedirs(OUT, exist_ok=True)

W, H = 6000, 2000   # W = X 向长度 6000，H = Y 向宽度 2000

PTS = {
    "地球": (410, 420),
    "月球": (365, 670),
    "金星": (700, 1580),
    "太阳": (1440, 1100),
    "火星": (3090, 1410),
    "谷神星": (3170, 1560),
    "土星": (3790, 800),
    "天王星": (4160, 1440),
    "海王星": (4660, 1120),
    "冥王星": (5110, 1630),
    "阋神星": (5560, 1320),
    "鸟神星": (5450, 440),
    "妊神星": (4750, 700),
    "木星": (3250, 350),
    "水星": (2500, 750),
}

ROUTE = ["地球", "金星", "太阳", "谷神星", "天王星", "冥王星", "鸟神星", "木星", "水星", "地球"]

# 标签偏移（dx, dy, anchor），dy 为 SVG 方向，负值向上
LBL = {
    "地球": (0, 55, "middle"),
    "月球": (0, 55, "middle"),
    "金星": (0, 55, "middle"),
    "太阳": (0, 55, "middle"),
    "火星": (-45, 12, "end"),
    "谷神星": (45, -12, "start"),
    "土星": (0, 55, "middle"),
    "天王星": (0, 55, "middle"),
    "海王星": (0, 55, "middle"),
    "冥王星": (0, 55, "middle"),
    "阋神星": (0, 55, "middle"),
    "鸟神星": (0, 55, "middle"),
    "妊神星": (0, 55, "middle"),
    "木星": (0, 55, "middle"),
    "水星": (0, 55, "middle"),
}


def svg_pt(name):
    x, y = PTS[name]
    return x, H - y


def header(w_mm, h_mm, vb=None):
    vb = vb or "0 0 %d %d" % (W, H)
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%smm" height="%smm" '
            'viewBox="%s" font-family="Microsoft YaHei, sans-serif">' % (w_mm, h_mm, vb))


def rings(with_label):
    out = []
    for name, (x, y) in PTS.items():
        sx, sy = x, H - y
        if name == "地球":
            out.append('<circle cx="%d" cy="%d" r="30" fill="none" stroke="#D01010" stroke-width="2"/>' % (sx, sy))
            out.append('<circle cx="%d" cy="%d" r="20" fill="none" stroke="#D01010" stroke-width="2"/>' % (sx, sy))
        else:
            out.append('<circle cx="%d" cy="%d" r="20" fill="none" stroke="#D01010" stroke-width="2"/>' % (sx, sy))
        if with_label:
            dx, dy, anchor = LBL[name]
            out.append('<text x="%d" y="%d" font-size="38" fill="#B00" text-anchor="%s" '
                       'dominant-baseline="middle">%s</text>' % (sx + dx, sy + dy, anchor, name))
    return "\n".join(out)


def route_layer():
    pts = []
    for n in ROUTE:
        x, y = svg_pt(n)
        pts.append("%d,%d" % (x, y))
    out = ['<polyline points="%s" fill="none" stroke="#1D5FA5" stroke-width="3" '
           'stroke-dasharray="30 22" opacity="0.55"/>' % " ".join(pts)]
    for i in range(len(ROUTE) - 1):
        a = svg_pt(ROUTE[i])
        b = svg_pt(ROUTE[i + 1])
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        out.append('<text x="%.0f" y="%.0f" font-size="26" fill="#1D5FA5" '
                   'text-anchor="middle" dominant-baseline="middle">%d</text>' % (mx, my - 22, round(d)))
    return "\n".join(out)


def build_training():
    s = [header(W, H)]
    s.append('<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H))
    s.append('<rect x="1" y="1" width="%d" height="%d" fill="none" stroke="#333" stroke-width="2"/>' % (W - 2, H - 2))
    s.append(route_layer())
    s.append(rings(True))
    s.append('<text x="60" y="140" font-size="120" fill="#333">太阳能电动车 · 复刻宇宙行 · 训练场地 6000×2000</text>')
    s.append('<text x="60" y="1920" font-size="70" fill="#888">红圆 Φ40 · 双圆外环 Φ60 · 初赛 9 段累计 12239 mm · 蓝色虚线为初赛顺序 · 数值为段长 mm</text>')
    s.append("</svg>")
    return "\n".join(s)


def build_plain():
    s = [header(W, H)]
    s.append('<rect width="%d" height="%d" fill="#ffffff"/>' % (W, H))
    s.append('<rect x="1" y="1" width="%d" height="%d" fill="none" stroke="#333" stroke-width="2"/>' % (W - 2, H - 2))
    s.append(rings(False))
    s.append("</svg>")
    return "\n".join(s)


def build_a2():
    # 1:20 -> 300 x 100 mm，置于 A2 竖版 420x594 中央
    s = ['<svg xmlns="http://www.w3.org/2000/svg" width="420mm" height="594mm" '
         'viewBox="0 0 420 594" font-family="Microsoft YaHei, sans-serif">']
    s.append('<rect width="420" height="594" fill="#ffffff"/>')
    s.append('<g transform="translate(60,247) scale(0.05)">')
    s.append('<rect x="1" y="1" width="%d" height="%d" fill="none" stroke="#333" stroke-width="10"/>' % (W - 2, H - 2))
    s.append(rings(True).replace('font-size="38"', 'font-size="60"')
             .replace('stroke-width="2"', 'stroke-width="4"'))
    s.append(route_layer().replace('font-size="26"', 'font-size="55"')
             .replace('stroke-width="3"', 'stroke-width="6"'))
    s.append("</g>")
    s.append('<text x="210" y="40" font-size="11" fill="#333" text-anchor="middle" '
             'font-weight="500">太阳能电动车赛项训练场地 1:20（A2）</text>')
    s.append('<text x="210" y="56" font-size="7" fill="#777" text-anchor="middle">'
             '实际尺寸 2000×6000 mm · 坐标系原点左下 · 整体布局核对用</text>')
    s.append("</svg>")
    return "\n".join(s)


for fn, content in [
    ("赛道_训练版_6000x2000mm.svg", build_training()),
    ("赛道_纯场地_6000x2000mm.svg", build_plain()),
    ("赛道_标注版_A2_1比20.svg", build_a2()),
]:
    p = os.path.join(OUT, fn)
    with open(p, "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote %-32s %7d bytes" % (fn, os.path.getsize(p)))
