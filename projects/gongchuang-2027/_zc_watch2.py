# -*- coding: utf-8 -*-
import subprocess, re, time
PY = r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/python/versions/3.13.12/python.exe"
CTL = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\_zcode_ctl.py"
def ev():
    r = subprocess.run([PY, CTL, "eval", "document.body.innerText"], capture_output=True, timeout=60)
    return (r.stdout.decode("utf-8","replace") + r.stderr.decode("utf-8","replace"))
prev = ev()
for i in range(4):
    time.sleep(20)
    cur = ev()
    m = re.search(r"(工作中|已工作)\s*\d+\s*分\s*\d+\s*秒", cur)
    print("t=%3ds len=%d growth=%+d timer=%s" % (20*(i+1), len(cur), len(cur)-len(prev), m.group(0) if m else "NONE"), flush=True)
    prev = cur
open("_zc_body.txt","w",encoding="utf-8").write(prev)
print("---TAIL---")
print(prev[-700:])
