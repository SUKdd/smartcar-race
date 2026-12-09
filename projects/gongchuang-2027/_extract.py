#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把 工创/材料 下所有 PDF 抽成纯文本，落到 _txt/ 同名 .txt"""
import os
import sys

import fitz

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "材料")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_txt")

os.makedirs(OUT, exist_ok=True)
count = 0
for dirpath, _, files in os.walk(ROOT):
    for fn in files:
        if not fn.lower().endswith(".pdf"):
            continue
        src = os.path.join(dirpath, fn)
        rel = os.path.relpath(src, ROOT).replace("\\", "__").replace("/", "__")
        dst = os.path.join(OUT, os.path.splitext(rel)[0] + ".txt")
        try:
            doc = fitz.open(src)
            parts = []
            for i, page in enumerate(doc):
                t = page.get_text("text").strip()
                if t:
                    parts.append("--- p%d ---\n%s" % (i + 1, t))
            doc.close()
            body = "\n".join(parts)
            with open(dst, "w", encoding="utf-8") as f:
                f.write(body)
            count += 1
            print("%6d chars  %s" % (len(body), os.path.basename(dst)))
        except Exception as e:
            print("FAIL %s: %s" % (fn, e))
print("共 %d 个 PDF" % count)
