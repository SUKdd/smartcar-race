#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""用 Word COM 把 .doc/.docx 模板转成纯文本，落到 _txt/。需要 anaconda python (win32com)。"""
import os
import sys

import win32com.client

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(
    BASE, "材料", "省赛通知", "2025中国大学生吉林省工创赛通知（2024.10.29）",
    "2025工创赛国赛-任务命题文档", "2025工创赛-任务命题文档",
)
OUT = os.path.join(BASE, "_txt")
os.makedirs(OUT, exist_ok=True)

word = win32com.client.Dispatch("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    for fn in sorted(os.listdir(SRC)):
        if not fn.lower().endswith((".doc", ".docx")):
            continue
        p = os.path.join(SRC, fn)
        doc = word.Documents.Open(p, ReadOnly=True)
        try:
            text = doc.Content.Text
            # 表格也要抽
            tbl_txt = []
            for i in range(1, doc.Tables.Count + 1):
                t = doc.Tables(i)
                rows = []
                for r in range(1, t.Rows.Count + 1):
                    cells = []
                    for c in range(1, t.Columns.Count + 1):
                        try:
                            cells.append(t.Cell(r, c).Range.Text.replace("\r\x07", "").strip())
                        except Exception:
                            cells.append("")
                    rows.append(" | ".join(cells))
                tbl_txt.append("[表%d]\n%s" % (i, "\n".join(rows)))
            body = text.replace("\r", "\n") + "\n\n" + "\n\n".join(tbl_txt)
            dst = os.path.join(OUT, "模板__" + os.path.splitext(fn)[0] + ".txt")
            with open(dst, "w", encoding="utf-8") as f:
                f.write(body)
            print("%6d chars  %s" % (len(body), fn))
        finally:
            doc.Close(False)
finally:
    word.Quit()
print("done")
