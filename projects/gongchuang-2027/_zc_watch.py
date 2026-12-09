# -*- coding: utf-8 -*-
import subprocess, sys, time, re
PY = r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/python/versions/3.13.12/python.exe"
CTL = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\_zcode_ctl.py"
JS = "document.body.innerText"

def ev():
    try:
        r = subprocess.run([PY, CTL, "eval", JS], capture_output=True, timeout=60)
        return r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
    except Exception as e:
        return "ERR " + repr(e)

a = ev()
print("SAMPLE1 len:", len(a))
m = re.search(r"工作中\s*\d+\s*分\s*\d+\s*秒", a)
n = re.search(r"已工作\s*\d+\s*分\s*\d+\s*秒", a)
print("工作中:", m.group(0) if m else "NONE")
print("已工作:", n.group(0) if n else "NONE")
print("停止生成 present:", "停止生成" in a)
time.sleep(14)
b = ev()
print("SAMPLE2 len:", len(b))
print("GROWTH:", len(b) - len(a))
open("_zc_body.txt", "w", encoding="utf-8").write(b)
