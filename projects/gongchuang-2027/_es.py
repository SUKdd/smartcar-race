#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Everything 命令行封装 —— 走 Everything 的 IPC，实时查 NTFS 索引，无需开 HTTP/ETP 服务。

用法:
    python _es.py "工创"                     # 搜索，输出路径
    python _es.py "工创" --ext pdf docx      # 限定扩展名
    python _es.py "工创" --json              # 输出 JSON（含大小/时间）
    python _es.py "工创" --full              # 全量字段（大小 修改时间 路径）
    python _es.py -q "ext:pdf 工创"          # 直接用 Everything 原生语法
    python _es.py --check                    # 检查 es.exe 与 Everything 是否可连

es.exe 输出的中文是系统 ACP（GBK），本脚本统一转 UTF-8。
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ES = os.path.join(HERE, "es.exe")


def run(query, limit=0, full=False, extra=None):
    if not os.path.exists(ES):
        raise SystemExit("es.exe 不存在: %s" % ES)
    args = [ES, "-no-header"]
    if limit:
        args += ["-n", str(limit)]
    if full:
        args += ["-size", "-dm", "-dc"]
    if extra:
        args += extra
    args.append(query)
    p = subprocess.run(args, capture_output=True)
    if p.returncode != 0:
        raise SystemExit("es.exe 退出码 %d: %s" % (p.returncode, p.stderr.decode("gbk", "replace")))
    return p.stdout.decode("gbk", "replace").splitlines()


def main():
    argv = sys.argv[1:]
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__)
        return
    if argv[0] == "--check":
        print("es.exe:", ES, "存在" if os.path.exists(ES) else "缺失")
        ver = subprocess.run([ES, "-version"], capture_output=True).stdout.decode("gbk", "replace").strip()
        print("版本:", ver)
        n = run("", limit=1)
        print("IPC 连通:", "是" if n else "否（Everything 未运行？）")
        return

    full = "--full" in argv
    as_json = "--json" in argv
    limit = 0
    ext = []
    query_parts = []
    i = 0
    raw = False
    while i < len(argv):
        a = argv[i]
        if a == "--ext":
            i += 1
            while i < len(argv) and not argv[i].startswith("--"):
                ext.append(argv[i].lstrip("."))
                i += 1
            continue
        if a == "-q":
            raw = True
        elif a == "--limit":
            i += 1
            limit = int(argv[i])
        elif a in ("--full", "--json"):
            pass
        else:
            query_parts.append(a)
        i += 1

    q = " ".join(query_parts)
    extra = None
    if ext and not raw:
        extra = ["-regex", "|".join(r"\.%s$" % e for e in ext)] if False else None
        # 用 Everything 原生语法更可靠
        q = q + " " + " ".join("ext:" + e for e in ext)

    lines = run(q, limit=limit, full=full, extra=extra)
    if as_json:
        out = []
        for ln in lines:
            ln = ln.strip()
            if not ln:
                continue
            if full:
                parts = ln.rsplit("\t", 2)
                if len(parts) == 3:
                    out.append({"path": parts[2], "size": parts[0], "mtime": parts[1]})
                else:
                    out.append({"path": ln})
            else:
                out.append({"path": ln})
        print(json.dumps(out, ensure_ascii=False, indent=1))
    else:
        for ln in lines:
            if ln.strip():
                print(ln)


if __name__ == "__main__":
    main()
