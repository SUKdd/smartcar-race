#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""太阳能电动车赛项初赛路径解算：各段距离、航向、转向角、累计距离。

坐标取自 2027 版《工程实践赛道命题与运行》表 2（单位 mm，场地 2000×6000）。
"""
import math

PTS = {
    "地球": (410, 420),
    "月球": (365, 670),
    "金星": (700, 1580),
    "太阳": (1440, 1100),
    "火星": (3090, 1410),
    "谷神星": (3170, 1560),
    "土星": (3790, 800),
    "天王星": (4160, 1440),
    "海王星": (4660, 1120),
    "冥王星": (5110, 1630),
    "阋神星": (5560, 1320),
    "鸟神星": (5450, 440),
    "妊神星": (4750, 700),
    "木星": (3250, 350),
    "水星": (2500, 750),
}

# 现场初赛顺序：地球 -> 金星 -> 太阳 -> 谷神星 -> 天王星 -> 冥王星 -> 鸟神星 -> 木星 -> 水星 -> 地球
ROUTE = ["地球", "金星", "太阳", "谷神星", "天王星", "冥王星", "鸟神星", "木星", "水星", "地球"]

coords = [PTS[n] for n in ROUTE]


def polar(a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return math.hypot(dx, dy), math.degrees(math.atan2(dy, dx))


def wrap(d):
    while d > 180:
        d -= 360
    while d <= -180:
        d += 360
    return d


print("序号  起点 → 终点        段长 mm   航向°    转向°   累计 mm")
print("-" * 66)
total = 0.0
prev = None
rows = []
for i in range(len(coords) - 1):
    a, b = coords[i], coords[i + 1]
    d, h = polar(a, b)
    total += d
    turn = 0.0 if prev is None else wrap(h - prev)
    rows.append((ROUTE[i], ROUTE[i + 1], d, h, turn, total))
    print("%2d    %-6s → %-6s  %8.1f  %7.2f  %7.2f  %8.1f" %
          (i + 1, ROUTE[i], ROUTE[i + 1], d, h, turn, total))
    prev = h

print("-" * 66)
print("初赛总距离 %.1f mm   命题值 12238 mm   偏差 %.1f mm" % (total, total - 12238))
print("标志点数 %d（地球两次）" % len(ROUTE))

# 转向汇总
left = sum(-t for *_, t, _ in [(r[0], r[1], r[2], r[3], r[4], r[5]) for r in rows] if t > 0)
right = sum(t for r in rows for t in [r[4]] if t < 0)
print("左转累计 %.1f°   右转累计 %.1f°" % (abs(sum(r[4] for r in rows if r[4] < 0)),
                                        sum(r[4] for r in rows if r[4] > 0)))
print("单次最大转向 %.1f°" % max(abs(r[4]) for r in rows))

# 场地边界检查
print("\n坐标范围 X[%d, %d]  Y[%d, %d]  场地 6000×2000" % (
    min(p[0] for p in coords), max(p[0] for p in coords),
    min(p[1] for p in coords), max(p[1] for p in coords)))
