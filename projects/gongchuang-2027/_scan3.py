# -*- coding: utf-8 -*-
"""扫描 复习资料\考前冲刺 与 复习资料\考研 下需要转 PDF 的 markdown。"""
import os
import sys
import time
import subprocess

BASE = os.path.dirname(
    [l.strip() for l in subprocess.run(
        ['es.exe', '-n', '50', '18课时学习计划.md'],
        capture_output=True).stdout.decode('gbk', 'replace').splitlines()
     if l.strip() and '.workbuddy-ai' not in l][0]
)
REV = os.path.join(BASE, '复习资料')


def scan(sub):
    d = os.path.join(REV, sub)
    if not os.path.isdir(d):
        return None
    mds, pdfs = [], set()
    for r, _, fs in os.walk(d):
        for f in fs:
            p = os.path.join(r, f)
            if f.lower().endswith('.md'):
                mds.append(p)
            elif f.lower().endswith('.pdf'):
                pdfs.add(p)
    need = []
    for m in mds:
        p = m[:-3] + '.pdf'
        if p not in pdfs:
            need.append((m, 'NO_PDF'))
        elif os.path.getmtime(m) > os.path.getmtime(p):
            need.append((m, 'MD_NEWER'))
    return d, mds, pdfs, need


if __name__ == '__main__':
    total = 0
    for sub in ('考前冲刺', '考研'):
        res = scan(sub)
        if res is None:
            print('MISSING SUBDIR:', sub)
            continue
        d, mds, pdfs, need = res
        print('=== %s: md=%d pdf=%d need=%d' % (sub, len(mds), len(pdfs), len(need)))
        for m, why in need:
            print('  %-9s %s  (md %s)' % (
                why,
                os.path.relpath(m, d),
                time.strftime('%Y-%m-%d %H:%M', time.localtime(os.path.getmtime(m)))))
        total += len(need)
    print('TOTAL NEED:', total)
