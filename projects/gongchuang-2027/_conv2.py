import json, os, subprocess, sys
PY = r"C:/Users/SKDD.I5-14600KF-SKDD/.workbuddy/binaries/python/versions/3.13.12/python.exe"
todo = json.load(open("_todo2.json", encoding="utf-8"))
out = []
for t in todo:
    title = os.path.splitext(os.path.basename(t["md"]))[0]
    print(">>> converting:", os.path.basename(t["md"]), flush=True)
    ok = False
    for attempt in (1, 2):
        r = subprocess.run([PY, "_md2pdf.py", t["md"], t["pdf"], "--title", title],
                           capture_output=True, timeout=600)
        log = (r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace"))
        if os.path.exists(t["pdf"]) and os.path.getsize(t["pdf"]) > 10000:
            ok = True
            print("    OK size=%d KB (attempt %d)" % (os.path.getsize(t["pdf"])//1024, attempt), flush=True)
            break
        print("    FAIL attempt %d rc=%d\n%s" % (attempt, r.returncode, log[-600:]), flush=True)
    t["ok"] = ok
    out.append(t)
json.dump(out, open("_conv_result.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\nDONE ok=%d fail=%d" % (sum(1 for t in out if t["ok"]), sum(1 for t in out if not t["ok"])))
