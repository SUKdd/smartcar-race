# -*- coding: utf-8 -*-
"""左/右直道中心线的完整虚实模式 + 顶部虚线路线追踪"""
from PIL import Image
img = Image.open(r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track/image1.png").convert("RGB")
w, h = img.size
px = img.load()
def is_black(p): return p[0] < 75 and p[1] < 75 and p[2] < 75

def pattern(x, y0, y1, label):
    runs = []; cur = None
    for y in range(y0, y1):
        t = is_black(px[x, y])
        if t and cur is None: cur = y
        if not t and cur is not None:
            runs.append((cur, y-1)); cur = None
    if cur is not None: runs.append((cur, y1-1))
    # 输出：实线段(>=8px) 与 虚线段
    out = []
    for a, b in runs:
        out.append(f"{a}-{b}({b-a+1})")
    print(f"{label} x={x}: {' '.join(out)}")

pattern(55, 100, 528, "LEFT-center ")
pattern(428, 100, 528, "RIGHT-center")
# 左道左边缘 x27 与右道右边缘 x456 是否有黑线
pattern(27, 140, 470, "LEFT-edge  ")
pattern(456, 140, 430, "RIGHT-edge ")
# 出口通道：黑斜线粗细
pattern(404, 165, 265, "DIAG-black ")
