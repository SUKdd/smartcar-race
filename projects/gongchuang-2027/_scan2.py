import os, json, datetime
BASE = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\20026学习‘\复习资料"
todo=[]; allmd=0
for sub in ["考前冲刺","考研"]:
    d=os.path.join(BASE,sub)
    if not os.path.isdir(d): print("MISSING",d); continue
    fs=sorted(os.listdir(d))
    mds=[f for f in fs if f.lower().endswith(".md")]
    pdfs=[f for f in fs if f.lower().endswith(".pdf")]
    print("=== %s : %d files, %d md, %d pdf ===" % (sub,len(fs),len(mds),len(pdfs)))
    for f in mds:
        allmd+=1
        md=os.path.join(d,f); pdf=md[:-3]+".pdf"
        if not os.path.exists(pdf):
            todo.append({"md":md,"pdf":pdf,"sub":sub,"why":"pdf-missing"}); print("  TODO missing :",f)
        elif os.path.getmtime(md)>os.path.getmtime(pdf)+1:
            todo.append({"md":md,"pdf":pdf,"sub":sub,"why":"md-newer"}); print("  TODO newer   :",f)
        else:
            print("  ok           :",f)
print("\ntotal md:",allmd,"| todo:",len(todo))
print("\n--- P/Q prefixed files in 考前冲刺 ---")
d=os.path.join(BASE,"考前冲刺")
for f in sorted(os.listdir(d)):
    if f[:2] in ("P1","P2","P3","Q1","Q2","Q3"):
        st=os.stat(os.path.join(d,f))
        print("  %-4s %-70s %8d  %s" % (f[:2],f,st.st_size,datetime.datetime.fromtimestamp(st.st_mtime).strftime("%m-%d %H:%M")))
json.dump(todo,open("_todo2.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
