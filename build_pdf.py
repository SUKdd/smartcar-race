# -*- coding: utf-8 -*-
"""生成赛道 PDF：1:1 实际尺寸版 + A0 工程图纸版。坐标单位统一为 pt。"""
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm as CM
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont

import track_geom as G

pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
F = 'STSong-Light'

BG = HexColor(G.C_BG)
ROAD = HexColor(G.C_ROAD)
CY = HexColor(G.C_CY)
DB = HexColor(G.C_DB)
MK = HexColor(G.C_MK)
LINE = HexColor(G.C_LINE)
DASH = HexColor(G.C_DASH)
TXT = HexColor(G.C_TXT)
GREY = HexColor('#444444')


# ------------------------------------------------------------------ 绘制核心
def draw_track(c, ox_pt, oy_pt, s):
    """ox_pt/oy_pt 为赛道左下角的 PDF 坐标(pt)，s 为缩放比例。"""

    def P(x, y):
        """px -> PDF pt。PDF 的 y 轴向上，故用 (YMAX - y) 翻转，
        使图上方向与原示意图一致（原图 y 向下）。"""
        return (ox_pt + (x - G.XMIN) * G.SX * s * CM,
                oy_pt + (G.YMAX - y) * G.SY * s * CM)

    def path(pts, close, fill, stroke=0):
        p = c.beginPath()
        q = [(a * G.SX, b * G.SY) for a, b in pts]
        p.moveTo(*P(*q[0]))
        for a, b in q[1:]:
            p.lineTo(*P(a, b))
        if close:
            p.close()
        if fill:
            c.drawPath(p, fill=1, stroke=stroke)
        else:
            c.drawPath(p, fill=0, stroke=1)

    # 背景 + 道路 + 内场 + 环岛
    c.setFillColor(BG)
    c.rect(ox_pt, oy_pt, 400 * s * CM, 440 * s * CM, fill=1, stroke=0)
    c.setFillColor(ROAD)
    path(G.LOOP1, True, True)
    c.setFillColor(BG)
    path(G.LOOP0, True, True)
    c.circle(*P(*G.RING_C), G.RING_R * s * CM, fill=1, stroke=0)

    # 避障虚线轨迹
    c.setStrokeColor(DASH)
    c.setLineWidth(1.2 * s * CM)
    c.setLineCap(1)
    c.setDash([2.2 * s * CM, 1.8 * s * CM], 0)
    for tr in (G.TRACK_34, G.TRACK_45, G.TRACK_5L):
        path(tr, False, False)
    c.setDash([], 0)

    # 中心线
    c.setStrokeColor(LINE)
    c.setLineWidth(3.7 * s * CM)
    c.setLineJoin(1)
    c.setLineCap(1)
    for seg in (G.LEFT_LINE, G.LEFT_LINE_LOW, G.RIGHT_LINE, G.S_CURVE):
        path(seg, False, False)
    q = [(a * G.SX, b * G.SY) for a, b in G.LEFT_LINE_DASH]
    c.setDash([6 * s * CM, 2 * s * CM], 0)
    c.line(*P(*q[0]), *P(*q[1]))
    c.setDash([], 0)

    # 车库起点虚线
    gx0, gx1, gy = G.GARAGE_DASH
    c.setDash([6 * s * CM, 7 * s * CM], 0)
    c.line(*P(gx0 * G.SX, gy * G.SY), *P(gx1 * G.SX, gy * G.SY))
    c.setDash([], 0)

    # 人行横道
    c.setFillColor(LINE)
    for a, b in G.CROSS_SEGS:
        x, y = P(a * G.SX, G.CROSS_Y0 * G.SY)
        c.rect(x, y, (b - a + 1) * G.SX * s * CM,
               (G.CROSS_Y1 - G.CROSS_Y0 + 1) * G.SY * s * CM, fill=1, stroke=0)

    # 出口黑斜线
    (dx0, dy0), (dx1, dy1) = G.DIAG
    c.setStrokeColor(LINE)
    c.setLineWidth(3.7 * s * CM)
    c.setLineCap(0)
    c.line(*P(dx0 * G.SX, dy0 * G.SY), *P(dx1 * G.SX, dy1 * G.SY))

    # 车库挡板 + 出口斜板标线
    c.setFillColor(CY)
    for (rx, ry, rw, rh) in G.GARAGE_RECTS:
        x, y = P(rx * G.SX, ry * G.SY)
        c.rect(x, y, rw * G.SX * s * CM, rh * G.SY * s * CM, fill=1, stroke=0)
    (rx0, ry0), (rx1, ry1) = G.RAMP_LINE
    c.setStrokeColor(CY)
    c.setLineWidth(G.RAMP_W * s * CM)
    c.setLineCap(0)
    c.line(*P(rx0 * G.SX, ry0 * G.SY), *P(rx1 * G.SX, ry1 * G.SY))

    # 锥桶（深蓝圆，按原图图标底宽 18px 绘制；实际底径 7.8cm）
    c.setFillColor(DB)
    for cx, cy in G.CONES:
        c.circle(*P(cx * G.SX, cy * G.SY), G.CONE_D / 2 * s * CM, fill=1, stroke=0)

    # 标记点
    c.setFillColor(MK)
    c.setStrokeColor(ROAD)
    c.setLineWidth(1.2 * s * CM)
    for num, cx, cy in G.MARKERS:
        c.circle(*P(cx * G.SX, cy * G.SY), G.MK_R * s * CM, fill=1, stroke=1)
    c.setFillColor(TXT)
    for i, (num, cx, cy) in enumerate(G.MARKERS):
        x, y = P(cx * G.SX, cy * G.SY)
        c.setFont(F, 11 * s * CM)
        c.drawCentredString(x, y - 3.8 * s * CM, G.CIRCLED[i])


# ------------------------------------------------------------------ 标注
def dim_h(c, x0, x1, y, label, fs=5.0):
    c.setStrokeColor(GREY)
    c.setFillColor(GREY)
    c.setLineWidth(0.4 * CM)
    c.line(x0, y, x1, y)
    for xx in (x0, x1):
        c.line(xx, y - 1.2 * CM, xx, y + 1.2 * CM)
    c.setFont(F, fs * CM)
    c.drawCentredString((x0 + x1) / 2, y + 1.6 * CM, label)


def dim_v(c, y0, y1, x, label, fs=5.0):
    c.setStrokeColor(GREY)
    c.setFillColor(GREY)
    c.setLineWidth(0.4 * CM)
    c.line(x, y0, x, y1)
    for yy in (y0, y1):
        c.line(x - 1.2 * CM, yy, x + 1.2 * CM, yy)
    c.saveState()
    c.translate(x - 1.8 * CM, (y0 + y1) / 2)
    c.rotate(90)
    c.setFont(F, fs * CM)
    c.drawCentredString(0, 0, label)
    c.restoreState()


# ================================================================== 1:1 版
def build_full():
    W, H = 430.0, 470.0
    c = canvas.Canvas('track_fullsize.pdf', pagesize=(W * CM, H * CM))
    ox = oy = 15.0 * CM
    draw_track(c, ox, oy, 1.0)
    dim_h(c, ox, ox + 400 * CM, 7 * CM, '400 cm（宽）')
    dim_v(c, oy, oy + 440 * CM, 7 * CM, '440 cm（长）')
    c.setFillColor(TXT)
    c.setFont(F, 6 * CM)
    c.drawString(15 * CM, (H - 11) * CM, '智能驾驶赛项 · 赛道制作图（1:1 实际尺寸）')
    c.setFont(F, 4 * CM)
    c.drawString(15 * CM, (H - 17) * CM,
                 '赛道长 4.4 m、宽 4.0 m，平铺于地面；蓝色为场地，白色为可行道路，黑线为车道中心线。')
    c.showPage()
    c.save()
    print('saved track_fullsize.pdf  %.0f x %.0f cm' % (W, H))


# ================================================================== A0 图纸
def build_drawing():
    W, H = 118.9, 84.1
    c = canvas.Canvas('track_drawing.pdf', pagesize=(W * CM, H * CM))

    def frame():
        c.setStrokeColor(TXT)
        c.setLineWidth(0.35 * CM)
        c.rect(1.5 * CM, 1.5 * CM, (W - 3) * CM, (H - 3) * CM, fill=0, stroke=1)
        c.setLineWidth(0.2 * CM)
        c.rect(2.0 * CM, 2.0 * CM, (W - 4) * CM, (H - 4) * CM, fill=0, stroke=1)

    def titlebar(sub):
        c.setFillColor(TXT)
        c.setFont(F, 4.6 * CM)
        c.drawString(3.2 * CM, (H - 6.0) * CM, '智能驾驶赛项  赛道制作图')
        c.setFont(F, 2.6 * CM)
        c.drawString(3.2 * CM, (H - 9.4) * CM, sub)
        c.setLineWidth(0.3 * CM)
        c.line(2.0 * CM, (H - 11.5) * CM, (W - 2.0) * CM, (H - 11.5) * CM)

    # ================= 第 1 页：主图 + 规格 + 图例
    frame()
    titlebar('赛道长 4.4 m、宽 4.0 m，平铺于地面')

    S = 1.0 / 7.0
    gw, gh = 400 * S, 440 * S
    ox = (2.0 + (58.0 - gw) / 2.0) * CM
    oy = (2.5 + (H - 14.0 - gh) / 2.0) * CM
    draw_track(c, ox, oy, S)
    dim_h(c, ox, ox + gw * CM, oy - 2.6 * CM, '400', fs=3.6)
    dim_v(c, oy, oy + gh * CM, ox - 2.6 * CM, '440', fs=3.6)
    c.setFillColor(TXT)
    c.setFont(F, 2.5 * CM)
    c.drawCentredString(ox + gw * CM / 2, oy + gh * CM + 1.3 * CM,
                        '赛道区域 400 cm × 440 cm（白/蓝分界即道路边缘）')

    # ---- 右侧信息栏
    IX = 61.0
    c.setStrokeColor(TXT)
    c.setLineWidth(0.25 * CM)
    c.line(IX * CM, 2.5 * CM, IX * CM, (H - 12.0) * CM)

    RX = IX + 2.0
    y = [H - 15.0]

    def head(t):
        c.setFillColor(TXT)
        c.setFont(F, 3.2 * CM)
        c.drawString(RX * CM, y[0] * CM, t)
        y[0] -= 1.2
        c.setStrokeColor(TXT)
        c.setLineWidth(0.2 * CM)
        c.line(RX * CM, y[0] * CM, (W - 3.0) * CM, y[0] * CM)
        y[0] -= 2.6

    def kv(k, v):
        c.setFillColor(TXT)
        c.setFont(F, 2.5 * CM)
        c.drawString(RX * CM, y[0] * CM, k)
        c.setFillColor(GREY)
        c.drawString((RX + 10.5) * CM, y[0] * CM, v)
        y[0] -= 2.8

    head('一、道具与场地规格')
    kv('锥桶', '实际底径 7.8 cm、高 8 cm，蓝色')
    kv('挡板', '宽 40 cm、高 50 cm，蓝色')
    kv('车库', '3 块挡板围成的开口矩形')
    kv('赛车', '不大于 40 × 28 × 15 cm')
    kv('道路', '宽约 56 cm，平铺地面')
    kv('中心线', '宽约 3.7 cm')
    kv('人行横道', '7 条，条纹宽 3.7 cm')

    y[0] -= 1.2
    head('二、图例')

    def swatch(kind, color, label, r=None):
        yy = y[0]
        if kind == 'rect':
            c.setFillColor(color)
            c.rect(RX * CM, yy * CM, 2.2 * CM, 1.5 * CM, fill=1, stroke=0)
        elif kind == 'dot':
            c.setFillColor(color)
            c.circle((RX + 0.75) * CM, (yy + 0.75) * CM, 0.75 * CM, fill=1, stroke=0)
        elif kind == 'dash':
            c.setStrokeColor(color)
            c.setLineWidth(0.5 * CM)
            c.setDash([0.9 * CM, 0.6 * CM], 0)
            c.line(RX * CM, (yy + 0.75) * CM, (RX + 2.2) * CM, (yy + 0.75) * CM)
            c.setDash([], 0)
        c.setFillColor(TXT)
        c.setFont(F, 2.5 * CM)
        c.drawString((RX + 3.2) * CM, (yy + 0.3) * CM, label)
        y[0] -= 2.8

    swatch('rect', LINE, '中心线 / 人行横道（黑）')
    swatch('dash', DASH, '避障轨迹（灰虚线）')
    swatch('rect', BG, '场地底面 / 环岛（蓝 #0671D1）')
    swatch('rect', CY, '挡板（青 #06C0D1）')
    swatch('dot', DB, '锥桶（深蓝 #0437AD）')
    swatch('dot', MK, '任务标记点 ①—⑧')

    y[0] -= 1.0
    head('三、赛道要素与图形来源')
    c.setFillColor(GREY)
    c.setFont(F, 2.5 * CM)
    for t in ('车库、避障区、环岛、S 弯、人行横道；',
              '标记点 ①—⑧ 及 3 个锥桶位置如图所示；',
              '锥桶位置赛前一个月以组委会通知为准，',
              '线下赛以现场搭建场地为准。',
              '本图依据原示意图重绘，原图约 3% 长宽',
              '比误差已按 4.0 m × 4.4 m 尺寸修正。'):
        c.drawString(RX * CM, y[0] * CM, t)
        y[0] -= 2.8

    c.showPage()

    # ================= 第 2 页：制作与搭建说明（两栏）
    frame()
    titlebar('制作与搭建说明')
    c.setFillColor(TXT)
    c.setFont(F, 3.6 * CM)
    c.drawString(4.0 * CM, (H - 16.0) * CM, '制作与搭建说明')

    FS = 2.5          # 正文字号 cm
    LH = 2.8          # 行距 cm
    TOP = H - 22.0

    def block(x0, y0, title, lines):
        c.setFillColor(TXT)
        c.setFont(F, 3.0 * CM)
        c.drawString(x0 * CM, y0 * CM, title)
        yy = y0 - 1.0
        c.setStrokeColor(TXT)
        c.setLineWidth(0.18 * CM)
        c.line(x0 * CM, yy * CM, (x0 + 52.0) * CM, yy * CM)
        yy = y0 - 4.2
        c.setFillColor(GREY)
        c.setFont(F, FS * CM)
        for t in lines:
            c.drawString(x0 * CM, yy * CM, t)
            yy -= LH
        return yy - 1.4

    LX, RX2 = 4.0, 62.0
    yl = block(LX, TOP, '一、下料与印刷', [
        '1. 整幅按 400 × 440 cm 下料，平铺于地面，',
        '   四边不得留缝或外扩。',
        '2. 蓝色（#0671D1）为底面印刷色，环岛同色；',
        '   道路为白色；中心线、人行横道、车库起点虚',
        '   线、出口斜线为黑色；挡板与出口斜板位置为',
        '   青色（#06C0D1）标线；避障轨迹为灰色虚线。',
        '3. 道路边缘即图中白/蓝分界线，位置不得改动；',
        '   其余标线允许 ±0.5 cm 误差。',
    ])
    yl = block(LX, yl, '二、标线尺寸', [
        '1. 车道中心线宽约 3.7 cm，沿道路中线铺设。',
        '2. 左车道中心线为虚实线：实线段 6 cm、空段',
        '   2 cm，交替布置。',
        '3. 人行横道共 7 条黑色条纹，条纹宽 3.7 cm、',
        '   间距 2.8 cm，位于标记点 ⑧ 与车库之间。',
        '4. 车库起点虚线 4 段，每段长 6 cm、间隔 7 cm，',
        '   位于车库开口外侧。',
    ])

    yr = block(RX2, TOP, '三、道具摆放', [
        '1. 挡板沿图中青色标线摆放，单块宽 40 cm、高',
        '   50 cm，可拼接；车库由 3 块挡板围成，顶部',
        '   开口为发车口，内部净空约 45 × 63 cm。',
        '2. 避障区内 3 个锥桶底径 7.8 cm、高 8 cm，',
        '   蓝色；图中位置为示意，赛前一个月以组委会',
        '   通知为准，线下赛以现场搭建场地为准。',
        '3. 环岛为直径约 61 cm 的圆形区域，车辆需绕',
        '   行一圈。',
    ])
    yr = block(RX2, yr, '四、比赛路径与任务', [
        '1. 车辆从车库出发，自标记点 ① 起沿 ①→②→',
        '   ③→④→⑤→⑥→⑦→⑧ 绕行两圈。',
        '2. ③—⑤ 之间按图中灰色虚线轨迹避开锥桶。',
        '3. ⑥ 处经过环岛需绕岛一圈后继续前进。',
        '4. ⑧ 处人行横道前停车 3 s，并语音播报或文本',
        '   显示"人行道前停车礼让行人"，等待横杆抬起。',
        '5. 第一圈经过车库不停车入库；第二圈完成全部',
        '   任务后自行倒车入库。',
    ])

    c.showPage()
    c.save()
    print('saved track_drawing.pdf  A0 landscape, 2 pages')


if __name__ == '__main__':
    build_full()
    build_drawing()
