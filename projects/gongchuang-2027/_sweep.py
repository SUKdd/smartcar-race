#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""多关键词扫描 Everything 索引 -> _sweep_result.{md,json}

路径用 es.exe 拿（纯路径行，无列），大小/时间/存在性用本地 os.stat 补。
"""
import json
import os
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ES = os.path.join(HERE, "es.exe")

KEYS = [
    "\u5de5\u521b",              # 工创
    "\u5de5\u7a0b\u8bad\u7ec3",  # 工程训练
    "\u673a\u521b",              # 机创
    "\u673a\u68b0\u521b\u65b0",  # 机械创新
    "\u5de5\u7a0b\u5b9e\u8df5",  # 工程实践
    "\u5de5\u521b\u8d5b",        # 工创赛
    "\u5de5\u8bad",              # 工训
]

rows = {}
for k in KEYS:
    p = subprocess.run([ES, "-no-header", "-n", "400", k], capture_output=True)
    for ln in p.stdout.decode("gbk", "replace").splitlines():
        ln = ln.strip()
        if not ln or not os.path.exists(ln):
            continue
        if os.path.isdir(ln) and not os.listdir(ln):
            continue
        try:
            st = os.stat(ln)
            size = st.st_size if not os.path.isdir(ln) else 0
        except OSError:
            size = -1
        rows.setdefault(ln, {"size": size, "keys": []})
        rows[ln]["keys"].append(k)

out = []
for path, v in rows.items():
    out.append({
        "path": path,
        "size": v["size"],
        "isdir": os.path.isdir(path),
        "hit": ",".join(sorted(set(v["keys"]))),
    })
out.sort(key=lambda r: (not r["isdir"], -r["size"]))

with open(os.path.join(HERE, "_sweep_result.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)


def h(n):
    if n < 0:
        return "?"
    for u in ("B", "K", "M", "G"):
        if n < 1024:
            return "%.0f%s" % (n, u) if u == "B" else "%.1f%s" % (n, u)
        n /= 1024.0
    return "%.1fT" % n


lines = ["| 大小 | 命中 | 路径 |", "|---|---|---|"]
for r in out:
    lines.append("| %s | %s | %s |" % ("DIR" if r["isdir"] else h(r["size"]), r["hit"], r["path"]))
with open(os.path.join(HERE, "_sweep_result.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines))

print("命中 %d 条" % len(out))
for r in out:
    print("%7s  %-14s  %s" % ("DIR" if r["isdir"] else h(r["size"]), r["hit"], r["path"]))
