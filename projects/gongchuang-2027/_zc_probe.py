# -*- coding: utf-8 -*-
import subprocess, re, time
PY = r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/python/versions/3.13.12/python.exe"
CTL = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\_zcode_ctl.py"
JS = "(function(){var el=document.querySelector('[contenteditable=\"true\"]');var p=el;for(var i=0;i<13;i++)p=p.parentElement;return p.innerText;})()"
def ev():
    r = subprocess.run([PY, CTL, "eval", JS], capture_output=True, timeout=60)
    return (r.stdout.decode("utf-8","replace") + r.stderr.decode("utf-8","replace"))
prev = ev()
print("base len:", len(prev), "| has Q1:", "Q1-概率论" in prev)
for i in range(4):
    time.sleep(20)
    cur = ev()
    ts = re.findall(r"(工作中|已工作)\s*\d+\s*分\s*\d+\s*秒", cur)
    allm = re.findall(r"(?:工作中|已工作)\s*\d+\s*分\s*\d+\s*秒", cur)
    print("t=%3ds len=%d growth=%+d last_timer=%s n_timer=%d" % (
        20*(i+1), len(cur), len(cur)-len(prev), allm[-1] if allm else "NONE", len(allm)), flush=True)
    prev = cur
open("_zc_panel.txt","w",encoding="utf-8").write(prev)
print("---TAIL 900---")
print(prev[-900:])
