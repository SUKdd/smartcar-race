import subprocess, os, sys
r = subprocess.run([r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\es.exe",
                    "-n", "30", "18课时学习计划.md"], capture_output=True)
out = r.stdout.decode("gbk", "replace")
lines = [l.strip() for l in out.splitlines() if l.strip()]
print("RAW:", lines)
for p in lines:
    if os.path.exists(p):
        root = os.path.dirname(p)
        print("ROOT=", root)
        print("SUBDIRS=", os.listdir(root))
        break
