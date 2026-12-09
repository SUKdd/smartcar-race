# -*- coding: utf-8 -*-
"""中心线几何重建：递归切分拟合「直线/圆弧」+ 用切点重接，保证相切、不出现凸起或硬拐"""
import numpy as np
from math import atan2, hypot, pi
from fitcore import fit_circle, fit_line

TOL_LINE = 0.85          # 直线拟合容差（原图像素）
R_MIN, R_MAX = 9.0, 4000.0


def _arc_tol(r):
    """圆弧容差：半径越大允许的偏差越大（避免把一段近圆曲线拆成多段不同半径的弧）"""
    return max(1.8, 0.035 * r)


def _line_of(P):
    c = P.mean(0)
    u, sv, vt = np.linalg.svd(P - c, full_matrices=False)
    return c, vt[0]


def _split(P, depth=0):
    if len(P) < 6 or depth > 24:
        c, d = _line_of(P)
        return [{'k': 'L', 'c': c, 'd': d, 'pts': P}]
    dl, il, d = fit_line(P)
    if dl <= TOL_LINE:
        c, d2 = _line_of(P)
        return [{'k': 'L', 'c': c, 'd': d2, 'pts': P}]
    dc, C, r, ic = fit_circle(P)
    if dc <= _arc_tol(r) and R_MIN < r < R_MAX:
        return [{'k': 'A', 'C': np.array(C, float), 'r': r, 'pts': P}]
    idx = int(ic) if dc < dl else int(il)
    idx = max(1, min(len(P) - 2, idx))
    if idx < 0.12 * len(P) or idx > 0.88 * len(P):
        idx = len(P) // 2          # 分割点太靠端部 -> 强制对半分，保证递归收敛
    return _split(P[:idx + 1], depth + 1) + _split(P[idx:], depth + 1)


def _merge(prims):
    out = [dict(prims[0], pts=prims[0]['pts'])]
    for pr in prims[1:]:
        last = out[-1]
        if last['k'] == 'L' and pr['k'] == 'L' and abs(float(last['d'] @ pr['d'])) > 0.9995:
            P = np.vstack([last['pts'], pr['pts']])
            if fit_line(P)[0] <= TOL_LINE:          # 合并后仍要真的直，否则会把曲线拉成弦
                c, d = _line_of(P)
                out[-1] = {'k': 'L', 'c': c, 'd': d, 'pts': P}
                continue
        if last['k'] == 'A' and pr['k'] == 'A' and \
                np.hypot(*(last['C'] - pr['C'])) < 4.5 and abs(last['r'] - pr['r']) < 2.5:
            P = np.vstack([last['pts'], pr['pts']])
            dc, C, r, _ = fit_circle(P)
            if dc <= _arc_tol(r) * 1.25:
                out[-1] = {'k': 'A', 'C': np.array(C, float), 'r': r, 'pts': P}
                continue
        out.append(dict(pr, pts=pr['pts']))
    return out


def _snap_hv(pr, deg=3.0):
    ang = abs(np.degrees(atan2(pr['d'][1], pr['d'][0]))) % 180
    for t in (0.0, 90.0, 180.0):
        if abs(ang - t) <= deg:
            P = pr['pts']
            if t in (0.0, 180.0):
                pr['d'] = np.array([1.0, 0.0])
                pr['c'] = np.array([P[:, 0].mean(), P[:, 1].mean()])
            else:
                pr['d'] = np.array([0.0, 1.0])
                pr['c'] = np.array([P[:, 0].mean(), P[:, 1].mean()])
            return


def _perp_foot(C, c, d):
    return c + float((np.array(C) - c) @ d) * d


def _circle_isect(C1, r1, C2, r2, near):
    d = float(np.linalg.norm(C2 - C1))
    if d < 1e-6 or d > r1 + r2 or d < abs(r1 - r2):
        return near
    a = (r1 * r1 - r2 * r2 + d * d) / (2 * d)
    h2 = r1 * r1 - a * a
    if h2 < 0:
        return near
    u = (C2 - C1) / d
    p = C1 + a * u
    n = np.array([-u[1], u[0]])
    h = h2 ** .5
    q1, q2 = p + h * n, p - h * n
    return q1 if np.hypot(*(q1 - near)) < np.hypot(*(q2 - near)) else q2


def fit_model(Q):
    """Q: 等距重采样后的中心线（原图像素，open）。返回 (verts, segs) 或 None"""
    if len(Q) < 4:
        return None
    prims = _merge(_split(Q))
    for pr in prims:
        if pr['k'] == 'L':
            _snap_hv(pr)
    n = len(prims)
    J = [None] * (n + 1)
    J[0] = np.array(Q[0], float)
    J[n] = np.array(Q[-1], float)
    for k in range(n - 1):
        A, B = prims[k], prims[k + 1]
        cur = (np.array(A['pts'][-1], float) + np.array(B['pts'][0], float)) / 2
        pt = cur
        if A['k'] == 'L' and B['k'] == 'L':
            v1, v2 = A['d'], B['d']
            den = v1[0] * v2[1] - v1[1] * v2[0]
            if abs(den) > 1e-6:
                t = ((B['c'][0] - A['c'][0]) * v2[1] - (B['c'][1] - A['c'][1]) * v2[0]) / den
                pt = A['c'] + t * v1
        elif A['k'] == 'L' and B['k'] == 'A':
            v = _perp_foot(B['C'], A['c'], A['d']) - B['C']
            nv = float(np.linalg.norm(v))
            if nv > 1e-6:
                pt = B['C'] + v / nv * B['r']
        elif A['k'] == 'A' and B['k'] == 'L':
            v = _perp_foot(A['C'], B['c'], B['d']) - A['C']
            nv = float(np.linalg.norm(v))
            if nv > 1e-6:
                pt = A['C'] + v / nv * A['r']
        else:
            if np.hypot(*(A['C'] - B['C'])) < 1.2 and abs(A['r'] - B['r']) < 1.2:
                pt = cur
            else:
                pt = _circle_isect(A['C'], A['r'], B['C'], B['r'], cur)
        if np.hypot(*(pt - cur)) > 30.0:      # 切点跑太远说明拟合不可信
            pt = cur
        J[k + 1] = pt
    V = [np.array(J[0], float)]
    segs = []
    for k, pr in enumerate(prims):
        p0, p1 = np.array(J[k], float), np.array(J[k + 1], float)
        if pr['k'] == 'L':
            segs.append(('L', len(V) - 1, len(V)))
        else:
            pm = np.array(pr['pts'][len(pr['pts']) // 2], float)
            segs.append(('A', len(V) - 1, len(V), pr['C'], pr['r'], pm))
        V.append(p1)
    return np.array(V, float), segs
