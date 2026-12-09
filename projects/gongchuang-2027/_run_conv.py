# -*- coding: utf-8 -*-
import json, os, subprocess, sys, time

PY = r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/python/versions/3.13.12/python.exe"
CWD = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创"

todo = json.load(open(os.path.join(CWD, "_todo_conv.json"), encoding="utf-8"))
results = []
for item in todo:
    md, pdf = item["md"], item["pdf"]
    title = os.path.splitext(os.path.basename(md))[0]
    ok = False
    err = ""
    for attempt in (1, 2):
        try:
            r = subprocess.run(
                [PY, os.path.join(CWD, "_md2pdf.py"), md, pdf, "--title", title],
                capture_output=True, timeout=240, cwd=CWD)
            if r.returncode == 0 and os.path.exists(pdf) and os.path.getsize(pdf) > 2000:
                ok = True
                break
            err = (r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"))[-500:]
        except Exception as e:
            err = repr(e)
        time.sleep(1)
    results.append({"md": os.path.basename(md), "pdf": pdf, "ok": ok,
                    "size": os.path.getsize(pdf) if os.path.exists(pdf) else 0, "err": err})
    print(("OK  " if ok else "FAIL") + "  " + os.path.basename(md), flush=True)

json.dump(results, open(os.path.join(CWD, "_conv_result.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print("DONE")
