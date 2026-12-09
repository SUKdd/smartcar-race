# -*- coding: utf-8 -*-
import subprocess, sys, time
P = r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/python/versions/3.13.12/python.exe"
CTL = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\_zcode_ctl.py"
D = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\20026学习‘\复习资料\考前冲刺"

msg = f"""只做一件事，做完就停：在 {D} 下写三份新资料，文件名必须是这三个，前缀 Q 不许改：
{D}\Q1-概率论-1104-大题模板速查卡.md
{D}\Q2-复变函数-1111-柯西块专项34分.md
{D}\Q3-通信原理-1121-D21先手包.md

动笔前先 listdir 那个目录 + Read 这些现有文件（只读，不许改原件，不许删）：
01-概率论-1104冲刺10天作战手册.md、01b-概率论-1104-94小时从零重排.md、01c-概率论-先卷后解-模拟卷与全解.md、01d-概率论-模拟卷二-先卷后解.md、S1-概率论-速成大白话-1104.md、02-复变函数与积分变换-速通手册.md、02b-复变函数-期中1111-只考1-3章重排.md、02c-复变函数-期中模拟卷-先卷后解.md、S2-复变函数-速成大白话-期中1111.md、03-通信原理-1121冲刺27天作战手册.md、03b-通信原理-模拟卷-先卷后解.md、S3-通信原理-速成大白话-1121.md

Q1 概率论（11-04 闭卷，考前 4 天到最后 1 小时都用）：把 01b §2 的模板骨架落成「照抄页」。结构：一、六类大题各一张卡（题干特征 / 第一步写什么 / 中间必写步骤 / 最后一句结论 / 自查点）；二、最容易丢分的书写动作（从 01c/01d 全解的批注里提，不自己造）；三、考场 120 分钟时间轴（哪分钟该在第几题）。每条末尾标来源（如「01c §三」）。

Q2 复变函数（11-11 期中，只考 1-3 章，闭卷）：专攻柯西积分块（总调度表记 34 分，期中最重）。结构：一、柯西定理/柯西积分公式/高阶导数的适用边界对照（三列表：条件 / 用哪个 / 典型错法）；二、02c 里 C1、C3、C4 三题的完整步骤拆解（只搬运，不改数字）；三、参数化与留数两种算法的取舍判据。来源限 02/02b/02c/S2。

Q3 通信原理（11-21，距今 21 天，先手包不是冲刺）：只做「框架先立起来」。结构：一、全课程主线一页图（用文字层级表示，标每章在整条链路的哪一段）；二、03b 模拟卷的题型分布表（题号 / 考点 / 分值 / 对应 03 号哪一节）；三、D21 阶段只该做的三件事与明确不该做的三件事。来源限 03/03b/S3。

铁律：只从现有文件提取，不许编题、不许补原文件没有的结论；不给「大概率」「其实」「你可以放心」「不用管」这类词；每份开头写清适用考试、日期、开卷还是闭卷；只写这三个文件，不动其他任何文件；写完回一句：三份各自字数 + 各自引用的来源文件数。"""

r = subprocess.run([P, CTL, "clear"], capture_output=True)
print("CLEAR:", (r.stdout.decode("utf-8","replace")+r.stderr.decode("utf-8","replace"))[-120:])
r = subprocess.run([P, CTL, "send", msg], capture_output=True)
print("SEND:", (r.stdout.decode("utf-8","replace")+r.stderr.decode("utf-8","replace"))[-300:])
time.sleep(1.0)
r = subprocess.run([P, CTL, "press", "Enter"], capture_output=True)
print("ENTER:", (r.stdout.decode("utf-8","replace")+r.stderr.decode("utf-8","replace"))[-120:])
