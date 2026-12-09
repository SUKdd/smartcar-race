# -*- coding: utf-8 -*-
"""派发 V 批次：数信/电磁场/检测技术三门补「题型模板与易错清单」层（体例照 U2）。"""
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
    "现在 11-01 17:55。U1-U3 已落盘并转 PDF，全书 1265 页也重做完了。这批补三门课的结构性缺口："
    "07 数字信号处理（1223）、08 电磁场与电磁波（1226）、09 检测技术及传感器（0104）"
    "目前都只有手册 + 模拟卷 + 速成三件套，缺「题型模板与易错清单」这一层，"
    "而这三场是连着考的，到时候没时间再补。\n"
    "在 " + D + " 下写三个文件，文件名必须与下面完全一致，前缀 V 不许改：\n"
    + D + "\\V1-数字信号处理-1223-题型模板与易错清单.md\n"
    + D + "\\V2-电磁场与电磁波-1226-题型模板与易错清单.md\n"
    + D + "\\V3-检测技术及传感器-0104-题型模板与易错清单.md\n"
    "\n动笔前先 Read 这四个源文件（只读，不许改原件，不许删）："
    "07-数字信号处理-1223冲刺作战手册.md、07b-数字信号处理-模拟卷-先卷后解-1223.md、"
    "S6-数字信号处理-速成大白话-1223.md、U2-通信原理-1121-题型模板与易错清单.md。"
    "另外各自再读本门的手册、模拟卷、速成页："
    "08-电磁场与电磁波-1226冲刺作战手册.md、08b-电磁场与电磁波-模拟卷-先卷后解-1226.md、"
    "S7-电磁场与电磁波-速成大白话-1226.md；"
    "09-检测技术及传感器-0104冲刺作战手册.md、09b-检测技术及传感器-模拟卷-先卷后解-0104.md、"
    "S8-检测技术及传感器-速成大白话-0104.md。\n"
    "\n三份统一体例，照 U2 的骨架写：\n"
    "一、按本门手册的卷结构列题型与分值，题型名、题数、配分照抄手册，不许自己设；\n"
    "二、每类题给一个可套的解题骨架——几步、每步写什么、判据是什么；"
    "骨架里的公式全部照手册/模拟卷原文抄，不许改写符号，不许合并成自己的写法；\n"
    "三、易错清单，每条写「错在哪 + 正确写法」，并标来源节号；\n"
    "四、开卷还是闭卷、可否带资料，照手册原话写，手册没写就不写。\n"
    "\n各份的侧重按本门卷面定，不要三份写成一样：\n"
    "V1 数信 1223 闭卷：筛选题看 07 手册里点名的变换对、滤波器指标换算、窗函数选择、"
    "DFT 对称性；只讲 07/07b 里出现过的题型。\n"
    "V2 电磁场 1226 闭卷：边界条件、镜像法、波导截止频率、极化与反射系数这几类，"
    "以 08 手册列出的为准，手册没列的类型不要加。\n"
    "V3 检测技术 0104 闭卷：传感器选型与误差链、电桥与信号调理、静态/动态特性指标换算，"
    "以 09 手册为准。\n"
    "\n铁律：只从上面列的源文件提取，不许编题、不许补原文件没有的结论、器件型号或数值参数；"
    "不用「大概率」「其实」「你可以放心」「不用管」这类词；"
    "每份开头写清适用考试、日期、开考时间、开闭卷——开考时间照源手册写，手册里没有就只写日期，不要猜；"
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
for i in range(6):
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
