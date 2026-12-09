import os, json
ROOT = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\20026学习‘"
BASE = os.path.join(ROOT, "复习资料")
todo = []; allmd = 0; pfiles = []
for sub in ["考前冲刺", "考研"]:
    d = os.path.join(BASE, sub)
    if not os.path.isdir(d):
        print("MISSING DIR:", d); continue
    print("=== %s (%d files) ===" % (sub, len(os.listdir(d))))
    for f in sorted(os.listdir(d)):
        full = os.path.join(d, f)
        if f.startswith(("P1-","P2-","P3-")) and f.lower().endswith(".md"):
            pfiles.append(sub + "/" + f)
        if not f.lower().endswith(".md"): continue
        allmd += 1
        md = full
        pdf = md[:-3] + ".pdf"
        if not os.path.exists(pdf):
            todo.append({"md": md, "pdf": pdf, "sub": sub, "why": "pdf-missing"})
        elif os.path.getmtime(md) > os.path.getmtime(pdf) + 1:
            todo.append({"md": md, "pdf": pdf, "sub": sub, "why": "md-newer"})
print()
print("total md:", allmd, "| todo:", len(todo))
for t in todo:
    print("  TODO", t["sub"], "|", t["why"], "|", os.path.basename(t["md"]))
print()
print("P1/P2/P3 md files:", len(pfiles))
for p in pfiles: print("  ", p)
json.dump(todo, open("_todo_conv.json","w",encoding="utf-8"), ensure_ascii=False, indent=1)
