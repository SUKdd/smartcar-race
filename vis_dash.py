"""渲染虚线轨迹候选像素，4倍放大便于目视辨形。"""
import json
from PIL import Image

IM = Image.open('image1.png').convert('RGB').crop((3, 3, 480, 527))
px = IM.load()
OFF = 3
BG = (6, 113, 209); CY = (6, 192, 209); DB = (4, 55, 173)
markers = [(242.5, 59.9), (172.8, 119.7), (324.2, 119.8), (429.3, 154.9),
           (120.5, 248.2), (371.1, 295.1), (237.5, 394.4), (429.3, 412.3)]
cones = [(319.0, 69.4), (171.4, 71.0), (241.1, 119.7)]


def at(x, y):
    return px[x-OFF, y-OFF]


def near(c, t, tol=45):
    return abs(c[0]-t[0]) < tol and abs(c[1]-t[1]) < tol and abs(c[2]-t[2]) < tol


def in_disc(x, y, cx, cy, r):
    return (x-cx)**2 + (y-cy)**2 <= r*r


S = 5
X0, Y0, X1, Y1 = 90, 40, 370, 150
im = Image.new('RGB', ((X1-X0)*S, (Y1-Y0)*S), (6, 113, 209))
d = im.load()
for y in range(Y0, Y1):
    for x in range(X0, X1):
        c = at(x, y)
        col = None
        if near(c, BG) or near(c, CY) or near(c, DB):
            col = c
        elif c[0] < 110 and c[1] < 110 and c[2] < 110:
            col = c
        elif c[0] > 250 and c[1] > 250 and c[2] > 250:
            col = (255, 255, 255)
        elif any(in_disc(x, y, mx, my, 13) for mx, my in markers) or \
                any(in_disc(x, y, cx, cy, 13) for cx, cy in cones):
            col = (187, 224, 227)
        else:
            col = (255, 0, 0)      # 虚线候选 -> 红
        for dx in range(S):
            for dy in range(S):
                d[(x-X0)*S+dx, (y-Y0)*S+dy] = col
im.save('vis_dash.png')
print("saved vis_dash.png  (红=虚线候选, 白=道路, 浅蓝=标记/锥桶圆)")
