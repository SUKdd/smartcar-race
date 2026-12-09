# -*- coding: utf-8 -*-
"""生成智能驾驶赛道矢量图 SVG（真实比例 400cm x 440cm）。"""
import json
from PIL import Image

# ---------------------------------------------------------------- 基本参数
IM = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
PX = IM.load()
OFF = 3
SX = 400.0 / 432.0          # px -> cm (x)
SY = 440.0 / 460.0          # px -> cm (y)

# 画布：赛道四周留 15cm 标注边距
MARGIN = 15.0
VB_W = 400.0 + 2 * MARGIN   # 430
VB_H = 440.0 + 2 * MARGIN   # 470


def X(x):
    """px -> SVG cm，x 向右；先减去赛道左边界，使赛道占满 400cm。"""
    return TR_X0 + (x - XMIN) * SX


def Y(y):
    """px -> SVG cm，y 向下；SVG 与图像同为 y 向下，无需翻转。"""
    return TR_Y0 + TR_H - (YMAX - y) * SY


def pts_to_path(pts, close=True):
    d = ["M %.2f %.2f" % (X(pts[0][0]), Y(pts[0][1]))]
    for x, y in pts[1:]:
        d.append("L %.2f %.2f" % (X(x), Y(y)))
    if close:
        d.append("Z")
    return " ".join(d)


import track_geom as TG
RING_C, RING_R = TG.RING_C, TG.RING_R
LOOP0, LOOP1 = TG.LOOP0, TG.LOOP1
XMIN, XMAX, YMIN, YMAX = TG.XMIN, TG.XMAX, TG.YMIN, TG.YMAX

# 赛道区域左上角在画布中的位置（cm）
TR_X0, TR_Y0 = MARGIN, MARGIN
TR_W, TR_H = 400.0, 440.0

# ---------------------------------------------------------------- 颜色
C_BG = "#0671D1"
C_ROAD = "#FFFFFF"
C_CY = "#06C0D1"
C_DB = "#0437AD"
C_MK = "#BBE0E3"
C_LINE = "#111111"
C_DASH = "#8A9AA6"
C_TXT = "#111111"

# ---------------------------------------------------------------- 重新测量细节
def at(x, y):
    return PX[x - OFF, y - OFF]


def is_black(c):
    return c[0] < 105 and c[1] < 105 and c[2] < 105


def is_cyan(c):
    return abs(c[0] - 6) < 45 and abs(c[1] - 192) < 45 and abs(c[2] - 209) < 45


def is_db(c):
    return abs(c[0] - 4) < 45 and abs(c[1] - 55) < 45 and abs(c[2] - 173) < 45


# 人行横道条纹：按列统计黑色像素
col_cnt = {}
for y in range(368, 396):
    for x in range(398, 456):
        if is_black(at(x, y)):
            col_cnt[x] = col_cnt.get(x, 0) + 1
stripes = sorted(x for x, n in col_cnt.items() if n >= 12)
cross_segs = []
if stripes:
    st = stripes[0]; prev = stripes[0]
    for v in stripes[1:]:
        if v - prev > 2:
            cross_segs.append((st, prev)); st = v
        prev = v
    cross_segs.append((st, prev))
CROSS_Y0, CROSS_Y1 = 371, 392
print("人行横道条纹:", cross_segs)

# 出口黑斜线：用 comp3 像素做最小二乘直线拟合
_bc = json.load(open('black_comps_full.json'))['comps']
_c3 = [(a, b) for a, b in _bc[3]]        # comp3 = 出口斜线
_n = len(_c3)
_mx = sum(p[0] for p in _c3) / _n
_my = sum(p[1] for p in _c3) / _n
_den = sum((p[0] - _mx) ** 2 for p in _c3)
_k = sum((p[0] - _mx) * (p[1] - _my) for p in _c3) / _den if _den else 0
# 取 y 范围端点
_ylo = min(p[1] for p in _c3); _yhi = max(p[1] for p in _c3)
x0 = _mx + (_ylo - _my) / _k if _k else _mx
x1 = _mx + (_yhi - _my) / _k if _k else _mx
y0, y1 = _ylo, _yhi
print("出口黑斜线: (%.1f,%.1f) -> (%.1f,%.1f)  k=%.3f  n=%d" % (x0, y0, x1, y1, _k, _n))

# 车库挡板（青色）bbox
cyan_pts = [(x, y) for y in range(258, 342) for x in range(335, 405) if is_cyan(at(x, y))]
cxs = [p[0] for p in cyan_pts]; cys = [p[1] for p in cyan_pts]
print("青色挡板区域 bbox: x[%d,%d] y[%d,%d]  n=%d" % (min(cxs), max(cxs), min(cys), max(cys), len(cyan_pts)))

# 锥桶（深蓝，排除环岛）
cone_pts = [(x, y) for y in range(40, 140) for x in range(150, 340) if is_db(at(x, y))]
print("锥桶像素数:", len(cone_pts))
CONES = [(319.0, 69.4), (171.4, 71.0), (241.1, 119.7)]
# 原图锥桶图标底宽 18px；实际锥桶底径 7.8cm（见规格表）
CONE_D = 18.0 * SX

# 标记点
MARKERS = [("1", 371.1, 295.1), ("2", 429.3, 154.9), ("3", 324.2, 119.8),
           ("4", 242.5, 59.9), ("5", 172.8, 119.7), ("6", 120.5, 248.2),
           ("7", 237.5, 394.4), ("8", 429.3, 412.3)]
MK_R = 8.95   # cm

# ---------------------------------------------------------------- 中心线（px 坐标）
LEFT_LINE = [(117, 92), (110, 94), (98, 96), (89, 99), (80, 103), (73, 107), (69, 111),
             (66, 115), (64, 119), (63, 123), (62, 127), (61, 131), (59, 135), (58, 139),
             (55.5, 148), (55.5, 160), (55.5, 172), (55.5, 180)]
LEFT_LINE_DASH = [(55.5, 188), (55.5, 300)]
LEFT_LINE_LOW = [(55.5, 308), (55.5, 320), (55.5, 335), (55.5, 350), (55.5, 365),
                 (55.5, 380), (55.5, 395), (55.5, 410), (55.5, 420)]

RIGHT_LINE = [(367, 92), (375, 94), (392, 98), (398, 102), (403, 107), (408, 112),
              (413, 116), (417, 120), (421, 124), (425, 129), (426, 134), (428, 139),
              (429, 144), (425, 167), (425, 200), (425, 250), (425, 300), (425, 350),
              (425, 394), (426, 422)]

S_CURVE = [(55.5, 420), (57, 422), (58, 425), (59, 428), (60.5, 431), (61.5, 434),
           (63.5, 437), (64.5, 440), (66.5, 443), (69, 446), (72, 449), (75, 452),
           (78, 455), (82, 458), (87, 461), (93, 464), (103.5, 467), (117.5, 470),
           (131.5, 467), (142, 464), (148, 461), (152.5, 458), (156.5, 455), (160, 452),
           (163, 449), (165.5, 446), (168, 443), (170, 440), (171.5, 437), (173.5, 434),
           (174.5, 431), (176, 428), (177, 422), (178.5, 419), (179, 413), (179.5, 407),
           (180, 398), (180.5, 395), (181.5, 392), (182.5, 389), (183.5, 386),
           (184.5, 383), (185.5, 380), (187.5, 377), (189.5, 374), (191, 371),
           (193.5, 368), (196, 365), (199, 362), (202.5, 359), (206.5, 356), (211, 353),
           (218, 350), (228.5, 347), (240, 344), (255, 347), (266, 350), (272, 353),
           (276.5, 356), (281, 359), (284, 362), (287, 365), (290, 368), (292.5, 371),
           (294.5, 374), (296.5, 377), (297.5, 380), (299, 383), (300.5, 386),
           (301, 389), (302, 392), (302.5, 395), (303, 398), (303.5, 401), (303.5, 404),
           (304, 407), (304, 410), (304, 413), (304.5, 416), (305, 419), (305.5, 422),
           (306.5, 425), (307.5, 428), (308.5, 431), (310, 434), (311.5, 437),
           (313.5, 440), (315.5, 443), (317.5, 446), (320, 449), (323, 452),
           (326.5, 455), (330.5, 458), (335.5, 461), (342, 464), (352.5, 467),
           (365.5, 470), (379.5, 467), (390, 464), (396, 461), (401.5, 458),
           (405.5, 455), (409, 452), (412, 449), (414, 446), (416.5, 443),
           (418.5, 440), (420.5, 437), (421.5, 434), (423.5, 431), (424.5, 428),
           (425.5, 425), (426, 422)]

# 车库起点虚线（y=262.5, x 347..393, 6实7空）
GARAGE_DASH = (347, 393, 262.5)

# 避障区虚线轨迹（px）
TRACK_34 = [(324, 120), (309, 122), (304, 120), (299, 118), (295, 113), (292, 110),
            (288, 106), (286, 101), (284, 97), (282, 91), (280, 88), (278, 84),
            (276, 80), (275, 77), (274, 73), (272, 70), (270, 67), (265, 62),
            (261, 58), (258, 56), (242, 60)]
TRACK_45 = [(242, 60), (225, 63), (221, 66), (218, 68), (215, 71), (214, 74),
            (212, 78), (210, 81), (209, 84), (208, 87), (207, 91), (206, 94),
            (205, 100), (204, 104), (202, 108), (200, 110), (198, 113), (194, 117),
            (190, 121), (188, 124), (172, 120)]
TRACK_5L = [(172, 120), (160, 116), (145, 110), (130, 104), (118, 98), (108, 106),
            (103, 114), (102, 122), (108, 128), (118, 131)]

# ---------------------------------------------------------------- 生成 SVG
LW = 3.7   # 中心线宽 cm


def poly(pts, close=False):
    return pts_to_path(pts, close)


svg = []
svg.append('<?xml version="1.0" encoding="UTF-8"?>')
svg.append('<svg xmlns="http://www.w3.org/2000/svg" version="1.1" '
           'width="%.0fcm" height="%.0fcm" viewBox="0 0 %.1f %.1f">' % (VB_W, VB_H, VB_W, VB_H))
svg.append('<title>智能驾驶赛项 赛道图 400cm x 440cm</title>')
svg.append('<desc>按组委会赛道示意图 1:1 重绘，赛道长 4.4m、宽 4m，平铺于地面。</desc>')
svg.append('<defs>'
           '<marker id="ar" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto">'
           '<path d="M0,0 L8,4 L0,8 z" fill="%s"/></marker>'
           '<marker id="arw" markerWidth="8" markerHeight="8" refX="4" refY="4" orient="auto">'
           '<path d="M0,0 L8,4 L0,8 z" fill="#FFFFFF"/></marker>'
           '</defs>' % C_TXT)

# 1 场地背景
svg.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>'
           % (TR_X0, TR_Y0, TR_W, TR_H, C_BG))
# 2 道路
svg.append('<path d="%s" fill="%s"/>' % (poly(LOOP1), C_ROAD))
# 3 内场
svg.append('<path d="%s" fill="%s"/>' % (poly(LOOP0), C_BG))
# 4 环岛（与场地底面同色，原图即为 #0671D1）
svg.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>'
           % (X(RING_C[0]), Y(RING_C[1]), RING_R, C_BG))

# 5 避障虚线轨迹
svg.append('<g fill="none" stroke="%s" stroke-width="1.2" stroke-linecap="round" '
           'stroke-dasharray="2.2 1.8">' % C_DASH)
svg.append('<path d="%s"/>' % poly(TRACK_34))
svg.append('<path d="%s"/>' % poly(TRACK_45))
svg.append('<path d="%s"/>' % poly(TRACK_5L))
svg.append('</g>')

# 6 中心线
svg.append('<g fill="none" stroke="%s" stroke-width="%.2f" stroke-linecap="round" '
           'stroke-linejoin="round">' % (C_LINE, LW))
svg.append('<path d="%s"/>' % poly(LEFT_LINE))
svg.append('<path d="%s" stroke-dasharray="%.2f %.2f"/>'
           % (poly(LEFT_LINE_DASH), 6.0, 2.0))
svg.append('<path d="%s"/>' % poly(LEFT_LINE_LOW))
svg.append('<path d="%s"/>' % poly(RIGHT_LINE))
svg.append('<path d="%s"/>' % poly(S_CURVE))
svg.append('</g>')

# 7 车库起点虚线
gx0, gx1, gy = GARAGE_DASH
svg.append('<path d="M %.2f %.2f L %.2f %.2f" stroke="%s" stroke-width="%.2f" '
           'stroke-dasharray="%.2f %.2f" fill="none"/>'
           % (X(gx0), Y(gy), X(gx1), Y(gy), C_LINE, LW, 6.0, 7.0))

# 8 人行横道条纹
for a, b in cross_segs:
    svg.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f" fill="%s"/>'
               % (X(a), Y(CROSS_Y0), (b - a + 1) * SX, (CROSS_Y1 - CROSS_Y0 + 1) * SY, C_LINE))

# 9 出口黑斜线
svg.append('<path d="M %.2f %.2f L %.2f %.2f" stroke="%s" stroke-width="%.2f" '
           'stroke-linecap="butt"/>'
           % (X(x0), Y(y0), X(x1), Y(y1), C_LINE, 3.4))

# 10 车库挡板 + 出口斜板标线（青）
svg.append('<g fill="%s">' % C_CY)
svg.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/>'
           % (X(341), Y(264), 5 * SX, 70 * SY))
svg.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/>'
           % (X(341), Y(333), 58 * SX, 4 * SY))
svg.append('<rect x="%.2f" y="%.2f" width="%.2f" height="%.2f"/>'
           % (X(394), Y(264), 5 * SX, 67 * SY))
svg.append('</g>')
# 出口斜板：沿道路左缘的青色标线
_rl0, _rl1 = TG.RAMP_LINE
svg.append('<path d="M %.2f %.2f L %.2f %.2f" stroke="%s" stroke-width="%.2f" '
           'fill="none" stroke-linecap="butt"/>'
           % (X(_rl0[0]), Y(_rl0[1]), X(_rl1[0]), Y(_rl1[1]), C_CY, TG.RAMP_W))

# 11 锥桶（深蓝圆，真实底径 7.8cm）
svg.append('<g fill="%s">' % C_DB)
for cx, cy in CONES:
    svg.append('<circle cx="%.2f" cy="%.2f" r="%.2f"/>' % (X(cx), Y(cy), CONE_D / 2))
svg.append('</g>')

# 12 标记点圆 + 编号
svg.append('<g stroke="#FFFFFF" stroke-width="1.2">')
for num, cx, cy in MARKERS:
    svg.append('<circle cx="%.2f" cy="%.2f" r="%.2f" fill="%s"/>'
               % (X(cx), Y(cy), MK_R, C_MK))
svg.append('</g>')
CIRCLED = ["\u2460", "\u2461", "\u2462", "\u2463", "\u2464", "\u2465", "\u2466", "\u2467"]
svg.append('<g font-family="Microsoft YaHei, SimHei, sans-serif" font-size="11" '
           'font-weight="bold" fill="%s" text-anchor="middle">' % C_TXT)
for i, (num, cx, cy) in enumerate(MARKERS):
    svg.append('<text x="%.2f" y="%.2f">%s</text>'
               % (X(cx), Y(cy) + 4.0, CIRCLED[i]))
svg.append('</g>')

# 13 尺寸标注
TB = "#333333"
svg.append('<g stroke="%s" stroke-width="0.5" fill="%s" font-family="Microsoft YaHei, SimHei, sans-serif" '
           'font-size="6">' % (TB, TB))
# 顶部宽度标注 400cm
svg.append('<path d="M %.2f %.2f L %.2f %.2f" marker-start="url(#arw)" marker-end="url(#ar)"/>'
           % (TR_X0, 7.5, TR_X0 + TR_W, 7.5))
svg.append('<text x="%.2f" y="5.6" text-anchor="middle">400 cm（宽）</text>' % (TR_X0 + TR_W / 2))
# 左侧高度标注 440cm
svg.append('<path d="M %.2f %.2f L %.2f %.2f" marker-start="url(#arw)" marker-end="url(#ar)"/>'
           % (7.5, TR_Y0, 7.5, TR_Y0 + TR_H))
svg.append('<text x="5.6" y="%.2f" text-anchor="middle" transform="rotate(-90 5.6 %.2f)">'
           '440 cm（长）</text>' % (TR_Y0 + TR_H / 2, TR_Y0 + TR_H / 2))
svg.append('</g>')

svg.append('</svg>')

open('track_1to1.svg', 'w', encoding='utf-8').write("\n".join(svg))
print("saved track_1to1.svg")
