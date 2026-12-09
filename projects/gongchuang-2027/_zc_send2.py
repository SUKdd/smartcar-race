# -*- coding: utf-8 -*-
import subprocess, sys, time, re
P = r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/python/versions/3.13.12/python.exe"
CTL = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\_zcode_ctl.py"
D = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\20026学习‘\复习资料\考前冲刺"
JS = "(function(){var el=document.querySelector('[contenteditable=\"true\"]');if(!el)return 'NO-EDITABLE';var p=el;for(var i=0;i<13;i++)p=p.parentElement;return p.innerText;})()"

def ev(expr):
    r = subprocess.run([P, CTL, "eval", expr], capture_output=True, timeout=90)
    return r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")

msg = f"""只做一件事，做完就停，不要等确认。做完这批就发一句汇报，别自己接新活。现在 11-01，概率论 11-04 开考、复变期中 11-11，这两门优先。在 {D} 下写三份新资料，文件名必须是这三个，前缀 R 不许改：
{D}\R1-概率论-1104-D2最后48小时作战卡.md
{D}\R2-概率论-1104-自测30题（题解分离）.md
{D}\R3-复变函数-1111-第1-3章陷阱集.md

动笔前先 listdir 那个目录 + Read 这些现有文件（只读，不许改原件，不许删）：
01-概率论-1104冲刺10天作战手册.md、01b-概率论-1104-94小时从零重排.md、01c-概率论-先卷后解-模拟卷与全解.md、01d-概率论-模拟卷二-先卷后解.md、P1-概率论-1104-D3急救三页纸.md、P2-概率论-1104-易错点回炉30条.md、Q1-概率论-1104-大题模板速查卡.md、S1-概率论-速成大白话-1104.md、02-复变函数与积分变换-速通手册.md、02b-复变函数-期中1111-只考1-3章重排.md、02c-复变函数-期中模拟卷-先卷后解.md、Q2-复变函数-1111-柯西块专项34分.md、S2-复变函数-速成大白话-期中1111.md

R1 概率论 D-2（离 11-04 只剩 2 天，这份是「取舍页」不是「汇总页」）：结构：一、三分法清单——必做（单位时间内涨分最多的题类）/ 可跳（考场遇到先跳）/ 必放弃（时间投进去不划算），每类给出判据一句话 + 对应 01c/01d 的题号；二、逐小时表，把考前 48 小时切成 12 个 4 小时块，每块写「做什么 + 到什么程度算过」，来源限 01b §2 与 01 号的 10 天排布；三、五条「现在还没做就别做了」的止损条。每条末尾标来源（如「01c §三」）。

R2 概率论自测 30 题（题解分离）：从 01c、01d 两卷里取原题重排，不许新编任何题、不许改数字。结构：一、题面区，30 题分六类（每题只给题干 + 分值 + 建议用时）；二、答案区另起一页，写「题号 / 答案关键步 / 对应全解位置」。答案区前加一行「先自己做满 90 分钟再看」。来源限 01c、01d。

R3 复变函数第 1-3 章陷阱集（11-11 闭卷，只考 1-3 章）：结构：一、20 条「这句话错在哪」判断题，每条给错误说法 + 订正 + 出处（从 02/02b 定义与定理的边界条件里提）；二、三类高频算错的式子（柯西积分、参数化、模与辐角主值）各给一个正确写法与一个典型错写并排；三、第 1-3 章各自「进考场前只看这一句」。来源限 02、02b、02c、S2。

铁律：只从现有文件提取，不许编题、不许补原文件没有的结论；不给「大概率」「其实」「你可以放心」「不用管」这类词；每份开头写清适用考试、日期、开闭卷；只写这三个文件，不动其他任何文件；写完回一句：三份各自字数 + 各自引用的来源文件数。"""

# 1) 确认活动面板属于复习任务
cur = ev(JS)
ok_panel = ("复习资料" in cur) and ("38-赛前" not in cur)
print("PANEL ok=%s len=%d hasQ1=%s" % (ok_panel, len(cur), "Q1-概率论" in cur))
if not ok_panel:
    print("ABORT: 活动面板不是复习会话"); sys.exit(2)

# 2) 清空 → 输入 → 回车
r = subprocess.run([P, CTL, "clear"], capture_output=True)
print("CLEAR:", (r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"))[-100:])
r = subprocess.run([P, CTL, "send", msg], capture_output=True)
print("SEND:", (r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"))[-240:])
time.sleep(1.0)
r = subprocess.run([P, CTL, "press", "Enter"], capture_output=True)
print("ENTER:", (r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"))[-100:])

# 3) 验证确实开跑
for i in range(3):
    time.sleep(15)
    t = ev(JS)
    ts = re.findall(r"(?:工作中|已工作)\s*\d+\s*分\s*\d+\s*秒", t)
    print("t=%2ds len=%d last=%s" % (15 * (i + 1), len(t), ts[-1] if ts else "NONE"))
    if ts and "工作中" in ts[-1]:
        print("CONFIRMED: 已开工")
        break
