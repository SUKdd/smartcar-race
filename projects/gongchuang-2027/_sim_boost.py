#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""充电模块（TPS61088 升压）的代码化仿真。

不依赖 SPICE 引擎，直接写状态方程用 numpy 积分。三部分：
  1. 平均模型跑直流工作点（验证设计值）
  2. 开关级模型跑稳态纹波（验证电感/电容取值）
  3. MPPT 注入旁路的 RC 滤波响应（验证会不会拖慢扰动观察法）

参数取自 06-电控详细设计报告.md 第 10 章。
"""
import math
import numpy as np

# ---------------- 设计参数 ----------------
VIN = 5.5          # 太阳能板工作点 V
VOUT = 7.94        # 目标输出 V
POUT = 2.0         # 输出功率 W
FSW = 500e3        # 开关频率 Hz
L = 33e-6          # 电感 H
COUT = 44e-6       # 输出电容 F
VF = 0.0           # 同步整流，无二极管压降

IOUT = POUT / VOUT
RLOAD = VOUT / IOUT
DUTY = 1 - VIN / VOUT

print("=" * 62)
print("1. 工作点（解析）")
print("=" * 62)
print("  Iout      = %.3f A" % IOUT)
print("  Rload     = %.1f Ω" % RLOAD)
print("  占空比 D  = %.4f" % DUTY)
IL_AVG = IOUT * VOUT / VIN
print("  IL_avg    = %.3f A" % IL_AVG)

dIL = VIN * (VOUT - VIN) / (L * FSW * VOUT)
print("  电流纹波  = %.4f A (%.0f%%)" % (dIL, dIL / IL_AVG * 100))
dV = IOUT * DUTY / (FSW * COUT)          # 负载放电段估算（偏保守）
dV2 = dIL / (8 * FSW * COUT)             # 电感纹波主导项
print("  电压纹波  = %.2f mV（负载放电估） / %.2f mV（电感纹波估）" % (dV * 1000, dV2 * 1000))
print("  临界电感  = %.1f µH（CCM 下限，L 低于此进 DCM）" %
      (VOUT * DUTY * (1 - DUTY) ** 2 / (2 * IOUT * FSW) * 1e6))

# ---------------- 平均模型 ----------------
print()
print("=" * 62)
print("2. 平均模型时域仿真（验证稳态收敛到 7.94V）")
print("=" * 62)


def run_avg(t_end=20e-3, dt=1e-7):
    """连续平均模型：用固定占空比 D 代替开关动作，不存在开关跳变。
    纹波在这一层被平均掉，只能验证直流工作点。"""
    n = int(t_end / dt)
    iL, vC = 0.0, VIN
    for _ in range(n):
        di = (VIN - (1 - DUTY) * vC) / L
        dv = ((1 - DUTY) * iL - vC / RLOAD) / COUT
        iL += di * dt
        vC += dv * dt
    return vC, iL


vC, iL_end = run_avg()
print("  收敛 Vout = %.3f V   目标 %.2f V   偏差 %+.2f%%" % (vC, VOUT, (vC / VOUT - 1) * 100))
print("  收敛 IL   = %.3f A   理论 %.3f A" % (iL_end, IL_AVG))
print("  纹波由下一节开关级模型给出，连续模型不含纹波")

# ---------------- 开关级模型 ----------------
print()
print("=" * 62)
print("3. 开关级模型（细步长，看真实纹波波形）")
print("=" * 62)


def run_sw(t_cycles=40, dt=None):
    T = 1 / FSW
    if dt is None:
        dt = T / 2000
    n = int(t_cycles * T / dt)
    iL, vC = IL_AVG, VOUT          # 从稳态附近起步
    vs, ils = [], []
    for k in range(n):
        t = k * dt
        on = (t % T) < DUTY * T
        s = 1 if on else 0
        di = (VIN - (1 - s) * vC) / L
        dv = ((1 - s) * iL - vC / RLOAD) / COUT
        iL += di * dt
        vC += dv * dt
        vs.append(vC); ils.append(iL)
    return np.array(vs), np.array(ils)


vs, ils = run_sw(t_cycles=300, dt=1/FSW/1000)
# LC 谐振 Q≈36、τ≈0.9ms，40 个周期远未衰减完。
# 只看最后一个开关周期，才是纯开关纹波，不含低频振荡。
n_last = int(1 / FSW / (1 / FSW / 1000))
lastv, lasti = vs[-n_last:], ils[-n_last:]
print("  Vout 均值 = %.3f V" % vs[-n_last:].mean())
print("  单周期纹波 = %.2f mV（解析 %.2f mV）" % ((lastv.max() - lastv.min()) * 1000, dV * 1000))
print("  IL  均值 = %.3f A   单周期纹波 %.3f A（解析 %.3f A）" %
      (lasti.mean(), lasti.max() - lasti.min(), dIL))
print("  注：全程峰峰会被 LC 谐振残余放大（Q≈36，τ≈0.9ms），所以只取最后一个周期")

# ---------------- 效率 ----------------
print()
print("=" * 62)
print("4. 损耗预算")
print("=" * 62)
RDS = 8e-3
loss_cond = IL_AVG ** 2 * RDS * 2
loss_sw = 0.5 * VOUT * IL_AVG * 20e-9 * FSW
loss_dcr = IL_AVG ** 2 * 30e-3
loss_sense = IL_AVG ** 2 * 0.02
loss_ctrl = 0.020
loss_core = 0.024
loss_total = loss_cond + loss_sw + loss_dcr + loss_sense + loss_ctrl + loss_core
for name, v in [("导通（Rds 8mΩ ×2）", loss_cond), ("开关（Qg 20nC）", loss_sw),
                ("电感铜损（DCR 30mΩ）", loss_dcr), ("采样电阻（0.02Ω）", loss_sense),
                ("控制与驱动", loss_ctrl), ("磁芯与杂散（估）", loss_core)]:
    print("  %-22s %.4f W" % (name, v))
print("  %-22s %.4f W" % ("合计", loss_total))
eta = POUT / (POUT + loss_total)
print("  理论效率 = %.1f%%（06 报告取保守值 95.8%%，差异在开关损耗估算）" % (eta * 100))

# ---------------- MPPT 注入 RC ----------------
print()
print("=" * 62)
print("5. MPPT 注入旁路的 RC 滤波")
print("=" * 62)
print("  要求：滤掉 10kHz PWM，同时不能拖慢 100ms 的扰动步进")
for R, C in [(10e3, 1e-6), (10e3, 0.22e-6), (10e3, 0.1e-6), (4.7e3, 0.22e-6)]:
    fc = 1 / (2 * math.pi * R * C)
    tau = R * C
    atten = 20 * math.log10(10e3 / fc) if fc > 0 else 0
    ripple_pwm = 3.3 / (10e3 / fc)
    print("  R=%4.1fk C=%5.2fµF  fc=%6.1fHz  τ=%5.2fms  PWM衰减%6.1fdB  残余%5.2fmV  %s"
          % (R / 1e3, C * 1e6, fc, tau * 1000, -atten, ripple_pwm * 1000,
             "太慢" if tau > 0.02 else ("合适" if tau < 0.01 else "勉强")))
print()
print("  扰动观察法周期 100ms，τ 应远小于此；同时 fc 要远低于 10kHz。")
print("  10k+1µF 的 τ=10ms 偏大，改 0.22µF 后 τ=2.2ms，兼顾两头。")
