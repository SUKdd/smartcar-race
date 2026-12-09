# -*- coding: utf-8 -*-
"""校验 PDF：页数 > 0，且无未渲染残留（〔X / \\frac / 裸 $ / \\otimes / \\begin）。"""
import sys, os, fitz

R = 'C:/Users/SKDD.I5-14600KF-SKDD/Desktop/20026\u5b66\u4e60\u2018/\u590d\u4e60\u8d44\u6599/\u8003\u524d\u51b2\u523a/'
NAMES = [
    'W6-\u6570\u5b57\u4fe1\u53f7\u5904\u7406-1223-\u8ba1\u7b97\u989830\u9053-\u5168\u6b65\u9aa4',
    'W7-\u7535\u78c1\u573a\u4e0e\u7535\u78c1\u6ce2-1226-\u8ba1\u7b97\u989830\u9053-\u5168\u6b65\u9aa4',
    'W8-\u68c0\u6d4b\u6280\u672f\u53ca\u4f20\u611f\u5668-0104-\u8ba1\u7b97\u989825\u9053-\u5168\u6b65\u9aa4',
]
BAD = ['\u3014X', '\u3010X', '\\frac', '$', '\\otimes', '\\begin', '\\sqrt']

for n in NAMES:
    p = R + n + '.pdf'
    d = fitz.open(p)
    t = ''.join(pg.get_text() for pg in d)
    hits = {b: t.count(b) for b in BAD if t.count(b)}
    print('%-44s pages=%-3d chars=%-6d size=%.0fKB %s' % (
        n[:44], d.page_count, len(t), os.path.getsize(p) / 1024, hits or 'clean'))
    d.close()
