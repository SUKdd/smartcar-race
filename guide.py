# -*- coding: utf-8 -*-
"""引导线层：点阵 -> 圆弧虚线；箭头 -> 干净折线箭头"""
import numpy as np, cv2

MK = {1: (371.0, 295.1), 2: (429.4, 154.9), 3: (324.3, 120.0), 4: (242.5, 59.8),
      5: (172.8, 119.9), 6: (120.5, 248.1), 7: (237.5, 394.3), 8: (429.4, 412.3)}


def circle_fit(P):
    A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]
    b = (P ** 2).sum(1)
    sol, *_ = np.linalg.lstsq(A, b, rcond=None)
    cx, cy = float(sol[0]), float(sol[1])
    r = float(np.sqrt(sol[2] + cx * cx + cy * cy))
    return (cx, cy), r


def extract(src='x/word/media/image1.png'):
    img = cv2.imread(src)
    b, g, r = img[:, :, 0].astype(int), img[:, :, 1].astype(int), img[:, :, 2].astype(int)
    mn = np.minimum(np.minimum(b, g), r); mx = np.maximum(np.maximum(b, g), r)
    m = (((b - r) > 15) & (mn >= 140) & (mx <= 252)).astype(np.uint8)
    for v in MK.values():                              # 先抠掉标记点圆盘，否则箭头会和圆连成一块
        cv2.circle(m, (int(round(v[0])), int(round(v[1]))), 11, 0, -1)
    white = (mn >= 230).astype(np.float32)
    frac = cv2.boxFilter(white, -1, (11, 11))
    n, lab, st, ce = cv2.connectedComponentsWithStats(m, 8)
    dots, arrows = [], []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        cx, cy = ce[i]
        if not (3 <= a <= 260):
            continue
        if max(w, h) > 18:
            continue                                   # 细长 AA 边
        # 点阵必须落在白色路面上；箭头紧贴标记点圆盘，放宽阈值
        thr = 0.70 if a <= 12 else 0.38
        if frac[int(round(cy)), int(round(cx))] < thr:
            continue
        if a <= 12 and max(w, h) <= 5:
            dots.append((cx, cy, a))
        elif a >= 30:
            arrows.append((i, cx, cy, w, h, a))
    return img, m, lab, dots, arrows


def chains(dots, link=12.0):
    """把点连成若干条链（按最近邻贪心）"""
    pts = [np.array(d[:2]) for d in dots]
    used = [False] * len(pts)
    out = []
    for i in range(len(pts)):
        if used[i]:
            continue
        chain = [i]; used[i] = True
        # 向两端生长
        for _ in range(2):
            cur = chain[0] if _ == 0 else chain[-1]
            while True:
                best, bd = None, link
                for j in range(len(pts)):
                    if used[j]:
                        continue
                    d = float(np.hypot(*(pts[j] - pts[cur])))
                    if d < bd:
                        best, bd = j, d
                if best is None:
                    break
                if _ == 0:
                    chain.insert(0, best)
                else:
                    chain.append(best)
                used[best] = True
                cur = best
        if len(chain) >= 4:
            out.append([pts[k] for k in chain])
    return out


def chain_geom(chain):
    P = np.array(chain)
    (cx, cy), r = circle_fit(P)
    dev = np.abs(np.hypot(P[:, 0] - cx, P[:, 1] - cy) - r)
    print('    r=%.1f maxdev=%.2f' % (r, dev.max()))
    if dev.max() <= 1.5 and 6 < r < 4000:
        # 圆：用首末点定角度
        a0 = np.arctan2(P[0][1] - cy, P[0][0] - cx)
        a1 = np.arctan2(P[-1][1] - cy, P[-1][0] - cx)
        return ('A', (cx, cy), r, P[0], P[-1], a0, a1)
    return ('L', P[0], P[-1])


def arrow_shape(mask, i, lab):
    """返回 (箭尖, 臂端1, 臂端2)。先取相距最远的两点作臂端，再取离两端连线最远的点作箭尖。"""
    ys, xs = np.where(lab == i)
    P = np.c_[xs, ys].astype(float)
    d2 = ((P[:, None, :] - P[None, :, :]) ** 2).sum(-1)
    i1, i2 = np.unravel_index(int(d2.argmax()), d2.shape)
    e1, e2 = P[i1], P[i2]
    v = e2 - e1
    n = np.array([-v[1], v[0]]) / (np.linalg.norm(v) + 1e-9)
    tip = P[int(np.abs((P - e1) @ n).argmax())]
    return tip, e1, e2


def arrows_parametric(arrow_blobs, tip_r=12.5, arm=10.5, half_deg=30.0):
    """按「箭头指向最近标记点」的几何构造对称箭头，比直接拟合像素更干净"""
    out = []
    for (i, cx, cy, w, h, a) in arrow_blobs:
        mk = min(MK.values(), key=lambda v: (v[0] - cx) ** 2 + (v[1] - cy) ** 2)
        d = np.array([cx - mk[0], cy - mk[1]], float)
        d /= (np.linalg.norm(d) + 1e-9)
        tip = np.array(mk, float) + d * tip_r
        ends = []
        for sgn in (1, -1):
            t = np.radians(half_deg * sgn)
            Rm = np.array([[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]])
            ends.append(tip + Rm @ d * arm)
        out.append((tip, ends[0], ends[1]))
    return out
