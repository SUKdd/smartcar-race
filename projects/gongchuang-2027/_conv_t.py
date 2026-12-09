# -*- coding: utf-8 -*-
"""扫待转 + 批量转 PDF（T 批次）。复用 _scan3 的判据。"""
import json
import os
import subprocess
import sys

PY = r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/python/versions/3.13.12/python.exe"
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from _scan3 import scan  # noqa: E402

todo = []
for sub in ("考前冲刺", "考研"):
    res = scan(sub)
    if res is None:
        print("MISSING:", sub)
        continue
    d, mds, pdfs, need = res
    for m, why in need:
        todo.append({"md": m, "pdf": m[:-3] + ".pdf", "why": why})

print("TODO %d" % len(todo), flush=True)
out = []
for t in todo:
    title = os.path.splitext(os.path.basename(t["md"]))[0]
    print(">>> %s  [%s]" % (title, t["why"]), flush=True)
    ok = False
    for attempt in (1, 2):
        r = subprocess.run([PY, os.path.join(HERE, "_md2pdf.py"), t["md"], t["pdf"],
                            "--title", title],
                           capture_output=True, timeout=600, cwd=HERE)
        log = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
        if os.path.exists(t["pdf"]) and os.path.getsize(t["pdf"]) > 10000:
            ok = True
            print("    OK %.0f KB (attempt %d)" % (os.path.getsize(t["pdf"]) / 1024.0, attempt),
                  flush=True)
            break
        print("    FAIL attempt %d rc=%d\n%s" % (attempt, r.returncode, log[-700:]), flush=True)
    t["ok"] = ok
    out.append(t)

json.dump(out, open(os.path.join(HERE, "_conv_t_result.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("\nDONE ok=%d fail=%d" % (sum(1 for x in out if x["ok"]),
                                sum(1 for x in out if not x["ok"])))
