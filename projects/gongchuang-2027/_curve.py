#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""超级电容/电池放电曲线与降压表生成。

拿到组委会模组后先测容量，再改 --cap 重跑，重新打印降压表。

用法:
    python _curve.py                          # 默认 20F（组委会模组估算值）
    python _curve.py --cap 18                 # 实测 18F
    python _curve.py --cap 33.3 --v0 8.1      # 自备电容组
    python _curve.py --cap 20 --load 2.6      # 负载不是 3W
"""
import argparse
import math


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cap", type=float, default=20.0, help="等效容量 F")
    ap.add_argument("--v0", type=float, default=7.94, help="初始电压 V")
    ap.add_argument("--load", type=float, default=3.0, help="恒功率负载 W")
    ap.add_argument("--time", type=float, default=180.0, help="运行时长 s")
    ap.add_argument("--step", type=float, default=15.0, help="表格步长 s")
    ap.add_argument("--speed", type=float, default=85.0, help="初始车速 mm/s，用于估里程")
    ap.add_argument("--linear", action="store_true",
                    help="用恒压驱动模型（P∝V，电压线性下降），电机直挂电容时应选这个")
    a = ap.parse_args()

    print("C=%.1fF  V0=%.2fV  P=%.1fW  T=%.0fs" % (a.cap, a.v0, a.load, a.time))
    print()
    print("| 时刻 | 电压 | 相对转速 | 累计里程 mm |")
    print("|---|---|---|---|")

    dist = 0.0
    prev_t = 0.0
    t = 0.0
    slope = a.load / a.v0 / a.cap if a.linear else 0.0
    while t <= a.time + 1e-9:
        if a.linear:
            v = a.v0 - slope * t
            if v <= 0:
                print("| %.0fs | 0 V | 电已放空 | — |" % t)
                break
        else:
            v2 = a.v0 ** 2 - 2 * a.load * t / a.cap
            if v2 <= 0:
                print("| %.0fs | 0 V | 电已放空 | — |" % t)
                break
            v = math.sqrt(v2)
        ratio = v / a.v0
        if t > 0:
            # 本区间按两端平均转速积分里程
            if a.linear:
                v_prev = max(a.v0 - slope * prev_t, 0.0)
            else:
                v_prev = math.sqrt(max(a.v0 ** 2 - 2 * a.load * prev_t / a.cap, 0))
            dist += a.speed * ((v_prev + v) / 2) / a.v0 * (t - prev_t)
        print("| %.0fs | %.2f V | %.0f%% | %.0f |" % (t, v, ratio * 100, dist))
        prev_t = t
        t += a.step

    if a.linear:
        v_end = a.v0 - slope * a.time
        if v_end > 0:
            print()
            print("%.0fs 末电压 %.2f V，转速比 %.0f%%，里程 %.0f mm（恒压驱动模型）" % (
                a.time, v_end, v_end / a.v0 * 100, dist))
        else:
            print()
            print("容量不足，跑不满 %.0fs" % a.time)
    else:
        v_end2 = a.v0 ** 2 - 2 * a.load * a.time / a.cap
        if v_end2 > 0:
            print()
            print("%.0fs 末电压 %.2f V，转速比 %.0f%%，里程 %.0f mm（恒功率模型）" % (
                a.time, math.sqrt(v_end2), math.sqrt(v_end2) / a.v0 * 100, dist))
        else:
            print()
            print("容量不足，跑不满 %.0fs" % a.time)


if __name__ == "__main__":
    main()
