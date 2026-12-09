# -*- coding: utf-8 -*-
"""Marching squares contour extraction + edge-list chaining (fixed)."""
import json, math
from collections import defaultdict
from PIL import Image

IM = Image.open('image1.png').convert('RGB')
IM = IM.crop((3, 3, 480, 527))   # drop the light page frame around the figure
W, H = IM.size
px = IM.load()
OFFX, OFFY = 3, 3

BG   = (6, 113, 209)
CYAN = (6, 192, 209)

def close(c, t, tol=40):
    return abs(c[0]-t[0]) <= tol and abs(c[1]-t[1]) <= tol and abs(c[2]-t[2]) <= tol

mask = [[0]*W for _ in range(H)]
for y in range(H):
    row = mask[y]
    for x in range(W):
        c = px[x, y]
        row[x] = 0 if (close(c, BG) or close(c, CYAN)) else 1

S = 4
W2, H2 = W*S, H*S
m2 = [[0]*(W2+1) for _ in range(H2+1)]
for y in range(H2):
    my = mask[y//S]
    row = m2[y]
    for x in range(W2):
        row[x] = my[x//S]

segs = []
for j in range(H2):
    r0, r1 = m2[j], m2[j+1]
    for i in range(W2):
        a = r0[i]; b = r0[i+1]; c = r1[i+1]; d = r1[i]
        idx = a | (b << 1) | (c << 2) | (d << 3)
        if idx == 0 or idx == 15:
            continue
        top    = (i+0.5, j)
        right  = (i+1, j+0.5)
        bottom = (i+0.5, j+1)
        left   = (i, j+0.5)
        # corners: a=TL b=TR c=BR d=BL ; idx = a|b<<1|c<<2|d<<3
        table = {
            1:  [(left, top)],                 # only TL
            2:  [(top, right)],                # only TR
            3:  [(left, right)],               # TL+TR
            4:  [(right, bottom)],             # only BR
            5:  [(left, top), (right, bottom)],# TL+BR (saddle)
            6:  [(top, bottom)],               # TR+BR
            7:  [(left, bottom)],              # TL+TR+BR
            8:  [(left, bottom)],              # only BL
            9:  [(top, bottom)],               # TL+BL
            10: [(left, bottom), (top, right)],# TR+BL (saddle)
            11: [(right, bottom)],            # TL+TR+BL (only BR is 0)
            12: [(left, right)],               # BL+BR
            13: [(top, right)],                # TL+BR+BL
            14: [(left, top)],                 # TR+BR+BL
        }
        segs.extend(table[idx])
print('segments:', len(segs))

# adjacency: point -> list of (edge_id, other_end)
def key(p):
    return (round(p[0], 2), round(p[1], 2))

adj = defaultdict(list)
for eid, (p, q) in enumerate(segs):
    kp, kq = key(p), key(q)
    adj[kp].append((eid, kq))
    adj[kq].append((eid, kp))

used = [False]*len(segs)
loops = []

for eid0 in range(len(segs)):
    if used[eid0]:
        continue
    p0, q0 = key(segs[eid0][0]), key(segs[eid0][1])
    used[eid0] = True
    loop = [p0, q0]
    cur, prev = q0, p0
    closed = False
    while True:
        nxt = None
        for (eid, other) in adj[cur]:
            if not used[eid]:
                nxt = (eid, other)
                break
        if nxt is None:
            # maybe we are back at start
            for (eid, other) in adj[cur]:
                if other == p0 and eid != eid0:
                    closed = True
                    break
            break
        eid, other = nxt
        used[eid] = True
        if other == p0:
            closed = True
            break
        loop.append(other)
        prev, cur = cur, other
        if len(loop) > len(segs)+5:
            break
    if closed and len(loop) > 40:
        loops.append(loop)

loops.sort(key=len, reverse=True)
print('loops:', [len(l) for l in loops[:10]])

def dp(pts, eps):
    if len(pts) < 3:
        return pts[:]
    keep = [False]*len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts)-1)]
    while stack:
        i, j = stack.pop()
        if j - i < 2:
            continue
        ax, ay = pts[i]; bx, by = pts[j]
        dx, dy = bx-ax, by-ay
        L = math.hypot(dx, dy)
        best, bi = -1.0, -1
        for k in range(i+1, j):
            x, y = pts[k]
            d = abs((x-ax)*dy - (y-ay)*dx)/L if L > 1e-9 else math.hypot(x-ax, y-ay)
            if d > best:
                best, bi = d, k
        if best > eps:
            keep[bi] = True
            stack.append((i, bi)); stack.append((bi, j))
    return [p for p, k in zip(pts, keep) if k]

out = []
for lp in loops:
    pts = [(x/S+OFFX, y/S+OFFY) for x, y in lp]
    for eps in (1.6, 1.2, 0.9, 0.6, 0.45, 0.3):
        sp = dp(pts, eps)
        if len(sp) <= 110:
            break
    area = 0.0
    for i in range(len(sp)):
        x1, y1 = sp[i]; x2, y2 = sp[(i+1) % len(sp)]
        area += x1*y2 - x2*y1
    out.append({'n_raw': len(lp), 'n_simpl': len(sp), 'eps': eps,
                'area': abs(area)/2.0, 'pts': sp})
    print('loop raw=%d simpl=%d eps=%.2f area=%.0f  first=%s' %
          (len(lp), len(sp), eps, abs(area)/2.0, sp[:4]))

json.dump(out, open('contours.json', 'w'))
print('saved contours.json')
