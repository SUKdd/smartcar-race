# -*- coding: utf-8 -*-
"""骨架化（Zhang-Suen）+ 骨架路径追踪，用于把「细长描边」换成定宽 stroke"""
import numpy as np


def thin(img):
    """img: uint8/bool 0/1 单通道。返回细化后的 0/1 图（Zhang-Suen）"""
    img = (img > 0).astype(np.uint8)
    while True:
        changed = False
        for step in (0, 1):
            P = np.pad(img, 1)
            p2 = P[:-2, 1:-1]; p3 = P[:-2, 2:]; p4 = P[1:-1, 2:]; p5 = P[2:, 2:]
            p6 = P[2:, 1:-1]; p7 = P[2:, :-2]; p8 = P[1:-1, :-2]; p9 = P[:-2, :-2]
            B = p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9
            A = ((p2 == 0) & (p3 == 1)).astype(np.uint8)
            for a, b in ((p3, p4), (p4, p5), (p5, p6), (p6, p7), (p7, p8), (p8, p9), (p9, p2)):
                A = A + ((a == 0) & (b == 1))
            if step == 0:
                c1, c2 = (p2 * p4 * p6) == 0, (p4 * p6 * p8) == 0
            else:
                c1, c2 = (p2 * p4 * p8) == 0, (p2 * p6 * p8) == 0
            m = (img == 1) & (B >= 2) & (B <= 6) & (A == 1) & c1 & c2
            if m.any():
                img[m] = 0
                changed = True
        if not changed:
            break
    return img


def trace_skel(sk):
    """骨架 -> 有序折线列表（坐标为 (y,x) 像素整数）"""
    pts = set(map(tuple, np.argwhere(sk)))
    if not pts:
        return []

    def nb(p):
        y, x = p
        out = []
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if dy == 0 and dx == 0:
                    continue
                q = (y + dy, x + dx)
                if q in pts:
                    out.append(q)
        return out

    visited = set()
    paths = []
    ends = [p for p in pts if len(nb(p)) == 1]

    def walk(st):
        path = [st]; visited.add(st); cur = st
        while True:
            nxt = [q for q in nb(cur) if q not in visited]
            if not nxt:
                break
            nxt.sort(key=lambda q: abs(q[0] - cur[0]) + abs(q[1] - cur[1]))
            cur = nxt[0]; visited.add(cur); path.append(cur)
        return path

    for st in ends:
        if st not in visited:
            p = walk(st)
            if len(p) >= 2:
                paths.append(p)
    for st in pts:                      # 剩余闭环
        if st not in visited:
            p = walk(st)
            if len(p) >= 2:
                paths.append(p)
    return paths


if __name__ == '__main__':
    import cv2, time
    L = np.load('_L.npy')
    mask = (L == 1)
    n, lab, st, ce = cv2.connectedComponentsWithStats(mask.astype(np.uint8), 8)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a < 100:
            continue
        t = time.time()
        sub = mask[y:y + h, x:x + w]
        sk = thin(sub)
        dt = cv2.distanceTransform((sub * 255).astype(np.uint8), cv2.DIST_L2, 5)
        vals = dt[sk > 0] * 2
        ps = trace_skel(sk)
        print('元件#%d bbox=(%d,%d,%d,%d) area=%d  线宽 中位%.1f 5%%~95%% %.1f~%.1f  骨架段数=%d 耗时%.1fs'
              % (i, x, y, w, h, a, np.median(vals), np.percentile(vals, 5), np.percentile(vals, 95),
                 len(ps), time.time() - t))


def trace_edges(sk):
    """按「端点/交叉点」把骨架切成若干条边，保证完整覆盖（分叉处不会走错）"""
    pts = set(map(tuple, np.argwhere(sk)))
    if not pts:
        return []

    def nb(p):
        y, x = p
        return [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                if (dy or dx) and (y + dy, x + dx) in pts]

    deg = {p: len(nb(p)) for p in pts}
    nodes = {p for p in pts if deg[p] != 2}
    used = set()

    def ek(a, b):
        return (a, b) if a <= b else (b, a)

    edges = []

    def walk(start, first):
        path = [start, first]
        used.add(ek(start, first))
        prev, cur = start, first
        while cur not in nodes:
            nxt = [q for q in nb(cur) if q != prev and ek(cur, q) not in used]
            if not nxt:
                break
            q = nxt[0]
            used.add(ek(cur, q))
            path.append(q)
            prev, cur = cur, q
        return path

    for n0 in nodes:
        for n1 in nb(n0):
            if ek(n0, n1) not in used:
                edges.append(walk(n0, n1))
    for p in pts:                       # 纯闭环
        if deg[p] == 2:
            for q in nb(p):
                if ek(p, q) not in used:
                    edges.append(walk(p, q))
    return [e for e in edges if len(e) >= 2]


def _nb_factory(pts):
    def nb(p):
        y, x = p
        return [(y + dy, x + dx) for dy in (-1, 0, 1) for dx in (-1, 0, 1)
                if (dy or dx) and (y + dy, x + dx) in pts]
    return nb


def prune_spurs(sk, max_len):
    """反复剪掉长度 <= max_len 的毛刺分支（骨架化在拐角/末端产生的假分叉）"""
    sk = sk.copy()
    for _ in range(200):
        pts = set(map(tuple, np.argwhere(sk)))
        if not pts:
            break
        nb = _nb_factory(pts)
        ends = [p for p in pts if len(nb(p)) == 1]
        if not ends:
            break
        removed = False
        for e in ends:
            path = [e]
            prev, cur = None, e
            hit = False
            while len(path) <= max_len:
                nxt = [q for q in nb(cur) if q != prev]
                if len(nxt) != 1:
                    break
                prev, cur = cur, nxt[0]
                if len(nb(cur)) >= 3:
                    hit = True
                    break
                path.append(cur)
            if hit and len(path) > 1:
                for p in path[:-1]:
                    sk[p] = 0
                removed = True
                break
        if not removed:
            break
    return sk


def trace_paths(sk):
    """带方向偏好的骨架追踪：遇到 8 连通阶梯造成的假分叉时保持直行，
    真分叉处走完主干后，支干会在后续从自己的端点被单独走完。"""
    pts = set(map(tuple, np.argwhere(sk)))
    if not pts:
        return []
    nb = _nb_factory(pts)
    visited = set()
    paths = []
    ends = [p for p in pts if len(nb(p)) == 1]
    order = ends + list(pts)
    for st in order:
        if st in visited:
            continue
        path = [st]; visited.add(st)
        prev, cur = None, st
        while True:
            cand = [q for q in nb(cur) if q not in visited]
            if not cand:
                break
            if prev is None or len(cand) == 1:
                nxt = cand[0]
            else:
                dy, dx = cur[0] - prev[0], cur[1] - prev[1]
                n1 = (dy * dy + dx * dx) ** .5

                def score(q):
                    ey, ex = q[0] - cur[0], q[1] - cur[1]
                    n2 = (ey * ey + ex * ex) ** .5
                    return -(dy * ey + dx * ex) / (n1 * n2)

                cand.sort(key=score)
                nxt = cand[0]
            prev, cur = cur, nxt
            visited.add(cur); path.append(cur)
        if len(path) >= 2:
            paths.append(path)
    return paths
