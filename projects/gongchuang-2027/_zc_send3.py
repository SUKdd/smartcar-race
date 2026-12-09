# -*- coding: utf-8 -*-
"""派发 T 批次：补弱信号检测（速成+模拟卷）、数字化测量（模拟卷）。"""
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

# 用 es.exe 定位根目录，不手拼路径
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
    "现在 11-01 14:45。S1-S8 速成页已覆盖 8 门，P/Q/R 批次已完成，00c 一页纸也做了。"
    "这批补两个结构性缺口：弱信号检测 11-21 08:00 开卷 120 分钟，既没有速成页也没有模拟卷；"
    "数字化测量 11-28 13:30 开卷 120 分钟，没有模拟卷。\n"
    "在 " + D + " 下写三个文件，文件名必须与下面完全一致，前缀 T 不许改：\n"
    + D + "\\T1-弱信号检测-1121-速成大白话.md\n"
    + D + "\\T2-弱信号检测-1121-模拟卷先卷后解.md\n"
    + D + "\\T3-数字化测量-1128-模拟卷先卷后解.md\n"
    "\n动笔前先 Read 这四个源文件（只读，不许改原件，不许删）："
    "04-弱信号检测-1121冲刺27天作战手册.md、04b-弱信号检测-开卷工具包-1121.md、"
    "06-数字化测量技术-1128冲刺34天作战手册.md、06b-数字化测量-开卷工具包-1128.md。"
    "另外抽查 S5-数字化测量技术-速成大白话-1128.md，速成页照它的体例写。\n"
    "\nT1 弱信号检测速成大白话（11-21 08:00，开卷 120 分钟）：结构照 S 系列——"
    "一、这门课在考什么：题型与分值，取自 04 手册的卷结构，不要自己设；"
    "二、六个必背结论，每条一句话结论 + 一句什么时候用；"
    "三、三个最容易算错的式子，正确写法与典型错写并排给；"
    "四、开卷场怎么翻：哪一节对应哪类题，节号照 04b；"
    "五、进场前只看这一句。来源限 04、04b。\n"
    "\nT2 弱信号检测模拟卷先卷后解（开卷）：一、模拟卷，配分照 04 手册的卷结构，"
    "题型、题数、分值合计 100，建议用时 120 分钟；二、另起一页的答案区，逐题写"
    "「关键步 + 对应 04/04b 的节号」。题目只从 04、04b 已有的例题、公式、考点改写组合，"
    "不许引入这两份里没有的概念、器件型号或数值结论；开卷场，答案区要标出该题在 04b 的哪一节。\n"
    "\nT3 数字化测量模拟卷先卷后解（开卷）：同上体例，卷结构取 06 手册，来源限 06、06b，"
    "答案区标节号。06b 里已写明与同日 08:00 数字系统设计闭卷场是两门课，别混。\n"
    "\n铁律：只从 04、04b、06、06b 提取，不许编题、不许补原文件没有的结论；"
    "不用「大概率」「其实」「你可以放心」「不用管」这类词；"
    "每份开头写清适用考试、日期、开考时间、开卷与否、可带资料；"
    "只写这三个文件，不碰其他任何文件；"
    "写完回一句：三份各自字数 + 各自引用的来源节号。"
)

# 1) 校验活动面板
cur = ev(JS)
ok = ("复习资料" in cur) and ("38-赛前" not in cur)
print("PANEL ok=%s len=%d" % (ok, len(cur)))
if not ok:
    print("ABORT: 活动面板不是复习会话")
    sys.exit(2)

# 2) 清空 → 输入 → 回车
for act in ("clear",):
    r = subprocess.run([P, CTL, act], capture_output=True)
r = subprocess.run([P, CTL, "send", msg], capture_output=True)
print("SEND:", (r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"))[-200:])
time.sleep(1.0)
r = subprocess.run([P, CTL, "press", "Enter"], capture_output=True)
print("ENTER:", (r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"))[-120:])

# 3) 验证开跑：工作中计时出现且文本增长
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
