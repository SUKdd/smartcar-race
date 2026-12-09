# -*- coding: utf-8 -*-
"""ZCode 状态判读：活动面板内容 + 计时器 + 12 秒增长检测。"""
import subprocess
import re
import time

PY = r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/python/versions/3.13.12/python.exe"
CTL = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\_zcode_ctl.py"
JS = ("(function(){var el=document.querySelector('[contenteditable=\"true\"]');"
      "if(!el)return 'NO-EDITABLE';var p=el;for(var i=0;i<13;i++)p=p.parentElement;"
      "return p.innerText;})()")


def ev(expr=JS):
    r = subprocess.run([PY, CTL, "eval", expr], capture_output=True, timeout=90)
    return r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")


def timers(t):
    return re.findall(r"(工作中|已工作)\s*\d+\s*分\s*\d+\s*秒", t)


a = ev()
print("ACTIVE PANEL len=%d  contains 复习资料=%s" % (len(a), "复习资料" in a))
print("timers:", timers(a))
print("has 工作中:", "工作中" in a)
print("---TAIL 700---")
print(a[-700:])
time.sleep(13)
b = ev()
print("\nAFTER 13s len=%d growth=%+d timers=%s" % (len(b), len(b) - len(a), timers(b)))
open("_zc_panel3.txt", "w", encoding="utf-8").write(b)
