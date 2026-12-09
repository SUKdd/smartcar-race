# -*- coding: utf-8 -*-
"""派发 U 批次：复变期末速成（唯一缺速成层的考试）+ 通信原理题型模板 + 数系时序状态机专项。"""
import os
import re
import subprocess
import sys
import time

P = r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/python/versions/3.13.12/python.exe"
CTL = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\_zcode_ctl.py"
JS = ("(function(){var el=document.querySelector('[contenteditable=\"true\"]');"
      "if(!el)return 'NO-EDITABLE';var p=el;for(var i=0;i<13;i++)p=p.parentElement;"
      "return p.innerText;})()")

out = subprocess.run(['es.exe', '-n', '50', '18课时学习计划.md'],
                     capture_output=True).stdout.decode('gbk', 'replace')
BASE = os.path.dirname([l.strip() for l in out.splitlines()
                        if l.strip() and '.workbuddy-ai' not in l][0])
D = os.path.join(BASE, '复习资料', '考前冲刺')


def ev(expr=JS):
    r = subprocess.run([P, CTL, "eval", expr], capture_output=True, timeout=90)
    return r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")


msg = (
    "只做一件事，做完就停，不要等确认。做完这批发一句汇报，别自己接新活。\n"
    "现在 11-01 15:50。T1-T3 三份已落盘并转成 PDF。这批补三个结构性缺口："
    "复变函数期末 0105 是十门考试里唯一没有速成页的（S2 只覆盖期中 1-3 章）；"
    "通信原理、数字系统设计各自只有手册+模拟卷+速成，缺专项层。\n"
    "在 " + D + " 下写三个文件，文件名必须与下面完全一致，前缀 U 不许改：\n"
    + D + "\\U1-复变函数-0105期末-速成大白话.md\n"
    + D + "\\U2-通信原理-1121-题型模板与易错清单.md\n"
    + D + "\\U3-数字系统设计-1128-时序与状态机专项.md\n"
    "\n动笔前先 Read 这九个源文件（只读，不许改原件，不许删）："
    "10-复变函数与积分变换-0105期末冲刺作战手册.md、02-复变函数与积分变换-速通手册.md、"
    "10b-复变函数与积分变换-期末模拟卷-先卷后解-0105.md；"
    "03-通信原理-1121冲刺27天作战手册.md、03b-通信原理-模拟卷-先卷后解.md、"
    "S3-通信原理-速成大白话-1121.md；"
    "05-数字系统设计及仿真-1128冲刺34天作战手册.md、"
    "05b-数字系统设计-模拟卷-先卷后解-1128.md、S4-数字系统设计及仿真-速成大白话-1128.md。\n"
    "\nU1 复变函数期末速成（0105，闭卷）：结构照 S 系列——一、这门课在考什么：题型与分值，"
    "取 10 手册的卷结构；二、必背结论，每条一句话结论 + 一句什么时候用；"
    "三、最容易算错的式子，正确写法与典型错写并排；四、闭卷场怎么背：按考点分块给记忆顺序；"
    "五、进场前只看这一句。章节范围严格照 10 手册给的，1-3 章只做回炉不复述（期中已考过）。"
    "来源限 10、02、10b。\n"
    "\nU2 通信原理题型模板与易错清单（1121，闭卷）：一、按 03 手册的卷结构列题型与分值；"
    "二、每类题给一个可套的解题骨架（几步、每步写什么、判据是什么），骨架里的公式全部照"
    "03/03b 原文抄，不许改写符号；三、易错清单，每条写「错在哪 + 正确写法」，并标来源节号。"
    "不许新增 03、03b、S3 里没有的结论、器件型号或数值参数。\n"
    "\nU3 数字系统设计时序与状态机专项（1128，闭卷）：一、时序分析四类题逐类给步骤与公式——"
    "最高时钟频率、建立/保持余量、亚稳态、时钟偏斜，只讲 05/05b 里出现过的类型，没有的就别加；"
    "二、状态机三类写法（Moore / Mealy / 编码方式）对照，写清什么场合用哪种；"
    "三、三个最容易错的点，正确写法与错误写法并排。来源限 05、05b、S4。\n"
    "\n铁律：只从上面列的源文件提取，不许编题、不许补原文件没有的结论；"
    "不用「大概率」「其实」「你可以放心」「不用管」这类词；"
    "每份开头写清适用考试、日期、开考时间、闭卷——开考时间照源手册写，手册里没有就只写日期，不要猜；"
    "只写这三个文件，不碰其他任何文件；"
    "写完回一句：三份各自字数 + 各自引用的来源节号。"
)

cur = ev(JS)
ok = ("复习资料" in cur) and ("38-赛前" not in cur)
print("PANEL ok=%s len=%d" % (ok, len(cur)))
if not ok:
    print("ABORT: 活动面板不是复习会话")
    sys.exit(2)
if "工作中" in cur:
    print("ABORT: ZCode 仍在生成，先不发")
    sys.exit(3)

subprocess.run([P, CTL, "clear"], capture_output=True)
r = subprocess.run([P, CTL, "send", msg], capture_output=True)
print("SEND:", (r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"))[-160:])
time.sleep(1.0)
r = subprocess.run([P, CTL, "press", "Enter"], capture_output=True)
print("ENTER:", (r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"))[-100:])

prev = ""
for i in range(4):
    time.sleep(15)
    t = ev(JS)
    ts = re.findall(r"(?:工作中|已工作)\s*\d+\s*分\s*\d+\s*秒", t)
    print("t=%2ds len=%d growth=%+d last=%s" % (
        15 * (i + 1), len(t), len(t) - len(prev), ts[-1] if ts else "NONE"))
    prev = t
    if ts and "工作中" in ts[-1]:
        print("STATUS: RUNNING")
        break
else:
    print("STATUS: NOT-CONFIRMED")
