import subprocess, os, sys
ES = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\es.exe"
p = subprocess.run([ES, "18课时学习计划.md"], capture_output=True)
out = p.stdout.decode("gbk", "replace")
lines = [l.strip() for l in out.splitlines() if l.strip()]
print("RAW HITS:", len(lines))
for l in lines[:10]:
    print("  ", l)
cands = [l for l in lines if l.lower().endswith("18课时学习计划.md")]
if not cands:
    print("NO HIT"); sys.exit(1)
root = os.path.dirname(cands[0])
print("ROOT =", root)
base = os.path.join(root, "复习资料")
print("BASE exists:", os.path.isdir(base))
print("SUBDIRS:", os.listdir(base) if os.path.isdir(base) else "N/A")
