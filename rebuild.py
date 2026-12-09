# -*- coding: utf-8 -*-
"""几何重建 v3：各图层轮廓 -> 直线 + 圆弧
黑色细长描边改为「骨架中心线 + 定宽 stroke」，彻底消除宽度忽粗忽细。
输出 _geo_paths.json / _geo_paths_10.json，内容为「每层一段 SVG 片段」（坐标已是毫米）。
"""
import numpy as np, cv2, json
from math import atan2, hypot, pi
from fitcore import UP, resample, fit_chain, as_circle, as_rect, fit_circle, fit_line
from skel import thin, trace_paths
from strokefit import fit_model

TOL = 0.70
SNAP_DEG = 3.0
SKEL_TOL = 0.95          # 骨架折线拟合容差（原图像素）
MIN_COMP = 40            # 黑层最小连通域面积（原图像素²）


# ---------- 轮廓 -> 顶点表 + 图元 ----------
def prims_to_vs(prims):
    verts = [prims[0][1] if prims[0][0] == 'L' else prims[0][3]]
    segs = []
    for pr in prims:
        if pr[0] == 'L':
            segs.append(('L', len(verts) - 1, len(verts)))
            verts.append(pr[2])
        else:
            _, C, r, p0, p1, pm = pr
            segs.append(('A', len(verts) - 1, len(verts), C, r, pm))
            verts.append(p1)
    return np.array(verts, float), segs


def _nearest(Q, p, start=0):
    d = np.hypot(Q[start:, 0] - p[0], Q[start:, 1] - p[1])
    return int(start + d.argmin())


def refine(Q, prims, tol, depth=0):
    if depth > 2 or not prims:
        return prims
    idx, cur = [], 0
    for pr in prims:
        p0 = pr[1] if pr[0] == 'L' else pr[3]
        p1 = pr[2] if pr[0] == 'L' else pr[4]
        i0 = _nearest(Q, p0, cur)
        i1 = _nearest(Q, p1, i0)
        if i1 < i0:
            i0, i1 = i1, i0
        idx.append((i0, i1)); cur = i1
    out = []
    for pr, (i0, i1) in zip(prims, idx):
        seg = Q[i0:i1 + 1]
        if len(seg) < 4:
            out.append(pr); continue
        if pr[0] == 'L':
            dev = fit_line(seg)[0]
        else:
            C = np.array(pr[1], float)
            dev = float(np.abs(np.hypot(seg[:, 0] - C[0], seg[:, 1] - C[1]) - pr[2]).max())
        if dev <= tol * 1.6:
            out.append(pr)
        else:
            out.extend(refine(seg, fit_chain(seg, tol * 0.5), tol * 0.5, depth + 1))
    return out


def build(P, mask):
    r = as_circle(P, TOL, mask)
    if r:
        return ('C', r)
    rc = as_rect(P, TOL, mask)
    if rc is not None:
        return ('R', rc)
    Q = resample(np.vstack([P, P[:1]]), 1.0)
    return ('P',) + prims_to_vs(refine(Q, fit_chain(Q, TOL), TOL))


# ---------- 吸附 & 合并 ----------
def snap_and_merge(V, segs, closed=True):
    V = V.copy()
    for s in segs:
        if s[0] != 'L':
            continue
        i, j = s[1], s[2]
        dx, dy = V[j] - V[i]
        L = hypot(dx, dy)
        if L < 0.8:
            continue
        ang = abs(np.degrees(atan2(dy, dx))) % 180
        for target in (0.0, 90.0, 180.0):
            if abs(ang - target) <= SNAP_DEG:
                if target in (0.0, 180.0):
                    m = (V[i][1] + V[j][1]) / 2
                    V[i][1] = V[j][1] = m
                else:
                    m = (V[i][0] + V[j][0]) / 2
                    V[i][0] = V[j][0] = m
                break
    changed = True
    while changed:
        changed = False
        n = len(segs)
        for k in range(n):
            if not closed and k == n - 1:
                continue
            s1, s2 = segs[k], segs[(k + 1) % n]
            if s1[0] != 'L' or s2[0] != 'L' or s1[2] != s2[1]:
                continue
            a, b, c = s1[1], s1[2], s2[2]
            d1 = V[b] - V[a]; d2 = V[c] - V[b]
            n1, n2 = np.linalg.norm(d1), np.linalg.norm(d2)
            if n1 < 1e-6 or n2 < 1e-6:
                segs.pop(k); changed = True; break
            if float(d1 @ d2 / (n1 * n2)) > 0.9998:
                if k == n - 1:
                    segs[0] = ('L', a, c); segs.pop(n - 1)
                else:
                    segs[k] = ('L', a, c); segs.pop(k + 1)
                changed = True; break
    changed = True
    while changed:
        changed = False
        n = len(segs)
        for k in range(n):
            if not closed and k == n - 1:
                continue
            s1, s2 = segs[k], segs[(k + 1) % n]
            if s1[0] != 'A' or s2[0] != 'A' or s1[2] != s2[1]:
                continue
            if np.hypot(*(np.array(s1[3]) - np.array(s2[3]))) < 0.7 and abs(s1[4] - s2[4]) < 0.7:
                merged = ('A', s1[1], s2[2], s1[3], s1[4], s2[5])
                if k == n - 1:
                    segs[0] = merged; segs.pop(n - 1)
                else:
                    segs[k] = merged; segs.pop(k + 1)
                changed = True; break
    return V, segs


def seg_path(V, segs, sx, sy, closed=True):
    def M(p):
        return (p[0] * sx, p[1] * sy)
    d = []
    X, Y = M(V[segs[0][1]])
    d.append('M%.2f %.2f' % (X, Y))
    for s in segs:
        if s[0] == 'L':
            X, Y = M(V[s[2]])
            d.append('L%.2f %.2f' % (X, Y))
        else:
            _, i, j, C, r, pm = s
            p0, p1 = V[i], V[j]
            C = np.array(C, float)
            d0 = float(np.hypot(*(p0 - C))); d1 = float(np.hypot(*(p1 - C)))
            rr = max(r, d0, d1) * 1.0005
            # 端点允许比拟合半径远一点点（模型拟合的弧端点偏差可达 ~2.5px），
            # 但增长超过 2.6px 说明拟合不可信，退回直线
            if rr > r + 2.6 or 2 * rr < float(np.hypot(*(p1 - p0))) * 1.0005:
                X, Y = M(p1); d.append('L%.2f %.2f' % (X, Y)); continue
            r = rr
            v0 = p0 - C; v1 = p1 - C; vm = pm - C
            a0 = atan2(v0[1], v0[0]); a1 = atan2(v1[1], v1[0]); am = atan2(vm[1], vm[0])
            nrm = lambda x: x % (2 * pi)
            s1 = nrm(a1 - a0); s0 = nrm(a0 - a1)
            if nrm(am - a0) <= s1 + 1e-9 and s1 > 1e-9:
                sweep, span = 1, s1
            else:
                sweep, span = 0, s0
            large = 1 if span > pi else 0
            X, Y = M(p1)
            d.append('A%.2f %.2f 0 %d %d %.2f %.2f' % (r * sx, r * sy, large, sweep, X, Y))
    if closed:
        d.append('Z')
    return ''.join(d)


# ---------- 面填充层 ----------
def layer_fragment(mask, sx, sy, fill, stroke_mm, min_area=6, drop_thin_holes=False):
    m = (mask.astype(np.uint8)) * 255
    cnts, hier = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)
    H, W = mask.shape
    parts = []
    for ci, c in enumerate(cnts):
        ca = abs(cv2.contourArea(c)) / (UP * UP)
        if ca < min_area:
            continue
        x, y, w, h = cv2.boundingRect(c)
        if x <= 1 and y <= 1 and x + w >= W - 1 and y + h >= H - 1 and ca < 0.05 * w * h:
            continue                                    # 原图最外圈 1px 细边框
        if drop_thin_holes and hier is not None and hier[0][ci][3] != -1:
            per = cv2.arcLength(c, True) / UP
            if per > 0 and ca / per < 3.0:
                continue                                # 细长孔（车道线在路面里挖的缝）
        P = c.reshape(-1, 2).astype(float) / UP
        b = build(P, mask)
        if b[0] == 'C':
            C, r = b[1]
            X, Y = C[0] * sx, C[1] * sy
            parts.append('M%.2f %.2fA%.2f %.2f 0 1 0 %.2f %.2fA%.2f %.2f 0 1 0 %.2f %.2fZ'
                         % (X - r * sx, Y, r * sx, r * sy, X + r * sx, Y, r * sx, r * sy, X - r * sx, Y))
        elif b[0] == 'R':
            v = b[1]
            parts.append('M%.2f %.2fL%.2f %.2fL%.2f %.2fL%.2f %.2fZ'
                         % (v[0][0] * sx, v[0][1] * sy, v[1][0] * sx, v[1][1] * sy,
                            v[2][0] * sx, v[2][1] * sy, v[3][0] * sx, v[3][1] * sy))
        else:
            V, segs = snap_and_merge(b[1], b[2], True)
            parts.append(seg_path(V, segs, sx, sy, True))
    return ('<path fill="%s" fill-rule="evenodd" stroke="%s" stroke-width="%.2f" '
            'stroke-linejoin="round" d="%s"/>' % (fill, fill, stroke_mm, ''.join(parts)))


def _extend_ends(V, segs, half):
    """沿端点所在图元的切线方向，把路径两端各外延 half（补回骨架化侵蚀掉的半宽）"""
    V = V.copy()
    if len(V) < 2 or not segs:
        return V

    def tan(pr, at_start):
        if pr[0] == 'L':
            d = V[pr[2]] - V[pr[1]]
        else:
            C = np.array(pr[3], float)
            v = V[pr[1] if at_start else pr[2]] - C
            d = np.array([-v[1], v[0]])
        n = float(np.linalg.norm(d))
        return d / n if n > 1e-9 else None

    d = tan(segs[0], True)
    if d is not None:
        if float(d @ (V[0] - V[1])) < 0:
            d = -d
        V[0] = V[0] + d * half
    d = tan(segs[-1], False)
    if d is not None:
        if float(d @ (V[-1] - V[-2])) < 0:
            d = -d
        V[-1] = V[-1] + d * half
    return V


# ---------- 黑色层：矩形 + 定宽描边 ----------
def black_fragment(mask, sx, sy, img1=None, thr=110):
    n, lab, st, ce = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    PAD = 12
    out = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < MIN_COMP:
            continue
        if max(w, h) <= 160 and a / float(w * h) > 0.80:      # 紧凑实心 -> 矩形
            x0, y0, x1, y1 = x / UP, y / UP, (x + w) / UP, (y + h) / UP
            if img1 is not None:
                # 4x 上采样会让细条的边缘外扩 ~0.5px（cubic 振铃），改在 1x 原图上重新量
                X0, Y0 = int(np.floor(x0)), int(np.floor(y0))
                X1, Y1 = int(np.ceil(x1)) + 1, int(np.ceil(y1)) + 1
                sub1 = img1[Y0:Y1, X0:X1]
                m1 = (sub1.max(2) < thr).astype(np.uint8)
                n1, l1, st1, _ = cv2.connectedComponentsWithStats(m1, 8)
                cxi = int((x + w / 2) / UP) - X0
                cyi = int((y + h / 2) / UP) - Y0
                cxi = max(0, min(m1.shape[1] - 1, cxi)); cyi = max(0, min(m1.shape[0] - 1, cyi))
                lb = int(l1[cyi, cxi])
                if lb > 0:
                    bx, by, bw, bh, _ = st1[lb]
                    x0, y0 = X0 + bx, Y0 + by
                    x1, y1 = X0 + bx + bw, Y0 + by + bh
            x0, y0, x1, y1 = x0 * sx, y0 * sy, x1 * sx, y1 * sy
            out.append('<path fill="#111111" d="M%.2f %.2fL%.2f %.2fL%.2f %.2fL%.2f %.2fZ"/>'
                       % (x0, y0, x1, y0, x1, y1, x0, y1))
            continue
        # ⚠️ 必须只取该连通域自己的像素；用整块 mask 会把 bbox 内其它连通域（如人行横道条）也框进来
        sub = np.pad((lab[y:y + h, x:x + w] == i).astype(np.uint8), PAD)
        dt = cv2.distanceTransform((sub * 255).astype(np.uint8), cv2.DIST_L2, 5)
        sk = thin(sub)
        ps = trace_paths(sk)
        if not ps:
            continue
        allp = np.array([p for q in ps for p in q])
        wpx = 2.0 * float(np.percentile(dt[allp[:, 0], allp[:, 1]], 60)) / UP   # 原图像素
        for q in ps:
            if len(q) < 4:
                continue
            P = np.array([(c - PAD + x, r - PAD + y) for (r, c) in q], float) / UP
            seglen = float(np.hypot(*np.diff(P, axis=0).T).sum())
            if seglen < 1.5 * wpx:
                continue                       # 纯毛刺，会被主段圆头盖住
            if seglen < 4.0 * wpx:
                # 短条（人行横道条/虚线段与主线粘连时被切出来的）-> 画矩形，保持方角
                x0, y0 = P.min(0); x1, y1 = P.max(0)
                if (y1 - y0) >= (x1 - x0):
                    cx = (x0 + x1) / 2
                    x0, x1 = cx - wpx / 2, cx + wpx / 2
                    y0, y1 = y0 - wpx / 2, y1 + wpx / 2
                else:
                    cy = (y0 + y1) / 2
                    y0, y1 = cy - wpx / 2, cy + wpx / 2
                    x0, x1 = x0 - wpx / 2, x1 + wpx / 2
                out.append('<path fill="#111111" d="M%.2f %.2fL%.2f %.2fL%.2f %.2fL%.2f %.2fZ"/>'
                           % (x0 * sx, y0 * sy, x1 * sx, y0 * sy, x1 * sx, y1 * sy, x0 * sx, y1 * sy))
                continue
            Q = resample(P, 0.8)
            if len(Q) < 4:
                continue
            r = fit_model(Q)          # 按曲率分段拟合 + 切点重接，保证相切
            if r is None:
                continue
            V, segs = r
            # 端头改平口（原图是方形切断）；骨架化会把两端各侵蚀掉约半个线宽，先补回来。
            # ⚠️ 必须沿「切线」延伸：若用弦方向，圆弧端点会被拽离圆心，触发 seg_path 的
            #    「半径增幅过大 -> 退化成直线」保险，整条弧就没了。
            V = _extend_ends(V, segs, wpx / 2.0)
            out.append('<path fill="none" stroke="#111111" stroke-width="%.2f" stroke-linecap="butt" '
                       'stroke-linejoin="round" d="%s"/>' % (wpx * sx, seg_path(V, segs, sx, sy, False)))
    return ''.join(out)


if __name__ == '__main__':
    L = np.load('_L.npy')
    IMG1 = cv2.imread('x/word/media/image1.png')
    W0, H0 = 483, 528
    SX, SY = 4000.0 / W0, 4400.0 / H0
    for tag, f in (('', 1.0), ('_10', 0.1)):
        sx, sy = SX * f, SY * f
        out = {
            'white': layer_fragment(L == 4, sx, sy, '#F8F8F8', 0.45 * sx, 40, True),
            'cyan': layer_fragment(L == 3, sx, sy, '#00C0D0', 0.45 * sx, 6),
            'cone': layer_fragment(L == 2, sx, sy, '#0030A8', 0.45 * sx, 6),
            'black': black_fragment(L == 1, sx, sy, IMG1),
        }
        json.dump(out, open('_geo_paths%s.json' % tag, 'w'))
        print('scale %.1f  ' % f + '  '.join('%s=%d' % (k, len(v)) for k, v in out.items()))
