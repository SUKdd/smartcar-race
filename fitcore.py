# -*- coding: utf-8 -*-
"""几何拟合内核 v3
轮廓 -> 直线 + 圆弧：
  1) 先 RDP 取折线顶点（直线段自动合并成一条边）
  2) 贪心「最长延伸」：从当前点尽量往后延伸直线 / 圆弧，谁延伸得更远就用谁
预判圆/矩形时必须用「掩码实际填充率」校验，否则细长弧状描边会被误判成整圆。
"""
import numpy as np, cv2
from math import atan2, hypot, pi

UP = 4
R_MAX = 900.0          # 半径大于此值视为直线（像素）


def fit_line(P):
    c = P.mean(0)
    u, s, vt = np.linalg.svd(P - c, full_matrices=False)
    d = vt[0]
    n = np.array([-d[1], d[0]])
    dev = np.abs((P - c) @ n)
    return float(dev.max()), int(dev.argmax()), d


def fit_circle(P):
    A = np.c_[2 * P[:, 0], 2 * P[:, 1], np.ones(len(P))]
    b = (P ** 2).sum(1)
    try:
        sol, *_ = np.linalg.lstsq(A, b, rcond=None)
    except Exception:
        return 1e9, (0.0, 0.0), 1e9, 0
    cx, cy = float(sol[0]), float(sol[1])
    r2 = sol[2] + cx * cx + cy * cy
    if not np.isfinite(r2) or r2 <= 0:
        return 1e9, (0.0, 0.0), 1e9, 0
    r = float(np.sqrt(r2))
    dev = np.abs(np.hypot(P[:, 0] - cx, P[:, 1] - cy) - r)
    return float(dev.max()), (cx, cy), r, int(dev.argmax())


def resample(P, step):
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    if d[-1] < step:
        return P
    n = max(4, int(round(d[-1] / step)))
    t = np.linspace(0, d[-1], n)
    return np.c_[np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])]


def rdp(Q, eps):
    v = cv2.approxPolyDP(Q.reshape(-1, 1, 2).astype(np.float32), float(eps), False)
    v = v.reshape(-1, 2).astype(float)
    if len(v) == 0:
        return Q[[0, -1]]
    if hypot(*(v[0] - Q[0])) > 1e-6:
        v = np.vstack([Q[0], v])
    if hypot(*(v[-1] - Q[-1])) > 1e-6:
        v = np.vstack([v, Q[-1]])
    return v


def fit_chain(Q, tol, rmax=R_MAX, min_arc_deg=7.0):
    """Q: 开放折线（原图像素）。返回 [('L',p0,p1) | ('A',C,r,p0,p1,pmid)]"""
    v = rdp(Q, tol)
    n = len(v)
    if n < 2:
        return []
    out = []
    i = 0
    while i < n - 1:
        jL = i + 1
        while jL + 1 <= n - 1 and fit_line(v[i:jL + 2])[0] <= tol:
            jL += 1
        jC, C, r = i + 1, None, None
        while jC + 1 <= n - 1:
            d, Ct, rt, _ = fit_circle(v[i:jC + 2])
            if d <= tol and 3 < rt < rmax:
                jC += 1; C, r = Ct, rt
            else:
                break
        take_arc = (C is not None and jC - i >= 3 and jC >= jL + 3)
        if take_arc:
            a0 = atan2(v[i][1] - C[1], v[i][0] - C[0])
            a1 = atan2(v[jC][1] - C[1], v[jC][0] - C[0])
            span = abs((a1 - a0 + pi) % (2 * pi) - pi)
            if np.degrees(span) < min_arc_deg:
                take_arc = False
        if take_arc:
            out.append(('A', C, r, v[i], v[jC], v[(i + jC) // 2]))
            i = jC
        else:
            out.append(('L', v[i], v[jL]))
            i = jL
    return out


# ---------------- 掩码填充率校验 ----------------
def disk_fill(mask, Cu, r, pad=3):
    x0 = max(0, int(Cu[0] - r) - pad); x1 = min(mask.shape[1], int(Cu[0] + r) + pad)
    y0 = max(0, int(Cu[1] - r) - pad); y1 = min(mask.shape[0], int(Cu[1] + r) + pad)
    if x1 <= x0 or y1 <= y0:
        return 0.0
    sub = mask[y0:y1, x0:x1]
    cv = np.zeros(sub.shape, np.uint8)
    cv2.circle(cv, (int(Cu[0] - x0), int(Cu[1] - y0)), int(r), 1, -1)
    k = int(cv.sum())
    return float((sub & (cv > 0)).sum()) / k if k else 0.0


def rect_fill(mask, x0, y0, x1, y1):
    sub = mask[int(y0):int(y1) + 1, int(x0):int(x1) + 1]
    return float(sub.mean()) if sub.size else 0.0


def angular_span(P, C):
    a = np.sort(np.arctan2(P[:, 1] - C[1], P[:, 0] - C[0]))
    gaps = np.diff(np.r_[a, a[0] + 2 * pi])
    return 2 * pi - float(gaps.max())


def as_circle(P, tol, mask):
    dc, C, r, _ = fit_circle(P)
    if dc > tol * 1.3 or not (3 < r < 1e4):
        return None
    if angular_span(P, C) < 5.6:
        return None
    if disk_fill(mask, (C[0] * UP, C[1] * UP), r * UP) < 0.90:
        return None
    return C, r


def as_rect(P, tol, mask):
    x0, y0 = P.min(0); x1, y1 = P.max(0)
    if x1 - x0 < 1 or y1 - y0 < 1:
        return None
    dev = 0.0
    for p in P:
        dev = max(dev, min(abs(p[1] - y0), abs(p[1] - y1), abs(p[0] - x0), abs(p[0] - x1)))
    if dev > tol:
        return None
    if rect_fill(mask, x0 * UP, y0 * UP, x1 * UP, y1 * UP) < 0.90:
        return None
    return np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float)
