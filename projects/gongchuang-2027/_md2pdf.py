#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""md → PDF（教材级排版，单文档版）

管线：md → 保护代码/公式 → python-markdown → HTML(MathML) → 无头 Edge 打印 PDF

用法：
    python _md2pdf.py <输入.md> [输出.pdf] [--title 标题]

依赖：markdown / latex2mathml（已装）
"""
import os
import re
import subprocess
import sys
import tempfile
import urllib.parse

import markdown
import latex2mathml.converter as l2m

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# ---------------- LaTeX 预处理（latex2mathml 不支持的命令） ----------------
FIXES = [
    (r"\\[bB]igg?\s*", ""),          # \big \Big \bigg \Bigg
    (r"\\[bB]igl?\s*", ""),          # \bigl \Bigl
    (r"\\[bB]igr?\s*", ""),          # \bigr \Bigr
    (r"\\arg\b", r"\\operatorname{arg}"),
    (r"\\[dt]frac\b", r"\\frac"),    # \dfrac \tfrac
    (r"\\displaystyle\s*", ""),
    (r"\\\\(\[[0-9.]+(pt|em|mm)\])", r"\\\\"),   # cases 里 \\[4pt]
    (r"\\vert", "|"),
    (r"\\Vert", "\\|"),
]


def fix_tex(tex: str) -> str:
    for pat, rep in FIXES:
        tex = re.sub(pat, rep, tex)
    return tex


def tex_to_mathml(tex: str, display: str) -> str:
    try:
        return l2m.convert(fix_tex(tex), display=display)
    except Exception:
        # 转换失败就原样保留，至少不丢内容
        return '<code class="tex-fail">%s</code>' % (
            tex.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


# ---------------- md → HTML ----------------
def md_to_html(md_text: str) -> str:
    tokens = {}

    def stash(content: str, kind: str) -> str:
        key = "〔X%04d〕" % (len(tokens) + 1)
        tokens[key] = (kind, content)
        return key

    # 1. 围栏代码块
    def _fence(m):
        lang = (m.group(1) or "").strip()
        body = m.group(2)
        return stash('<pre><code class="lang-%s">%s</code></pre>' % (
            lang, body.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")), "html")

    md_text = re.sub(r"```([^\n]*)\n(.*?)```", _fence, md_text, flags=re.S)

    # 2. 行内代码
    md_text = re.sub(r"`([^`\n]+)`",
                     lambda m: stash("<code>%s</code>" % m.group(1).replace("&", "&amp;").replace("<", "&lt;"), "html"),
                     md_text)

    # 3. 块公式 $$...$$（必须先于行内）
    md_text = re.sub(r"\$\$(.+?)\$\$",
                     lambda m: stash(tex_to_mathml(m.group(1).strip(), "block"), "html"),
                     md_text, flags=re.S)

    # 4. 行内公式 $...$
    md_text = re.sub(r"(?<!\\)\$([^\$\n]+?)\$",
                     lambda m: stash(tex_to_mathml(m.group(1).strip(), "inline"), "html"),
                     md_text)

    html_body = markdown.markdown(
        md_text,
        extensions=["tables", "fenced_code", "sane_lists", "nl2br"],
    )

    # 还原 token（正文 + 目录）
    for key, (kind, content) in tokens.items():
        html_body = html_body.replace(key, content)
    return html_body


CSS = """
@page { size: A4; margin: 2.54cm 3.17cm; }
* { box-sizing: border-box; }
body {
  font-family: "Times New Roman", "SimSun", "宋体", serif;
  font-size: 12pt; line-height: 1.5; color: #000; margin: 0;
  text-align: justify;
}
h1 { font-family: "SimHei","黑体",sans-serif; font-size: 20pt; text-align: center;
     margin: 0 0 12pt; padding-bottom: 8pt; }
h2 { font-family: "SimHei","黑体",sans-serif; font-size: 15pt; font-weight: bold;
     margin: 18pt 0 10pt; page-break-after: avoid; }
h3 { font-family: "SimHei","黑体",sans-serif; font-size: 13pt; font-weight: bold;
     margin: 14pt 0 8pt; page-break-after: avoid; }
h4 { font-family: "SimHei","黑体",sans-serif; font-size: 12pt; font-weight: bold;
     margin: 10pt 0 6pt; page-break-after: avoid; }
p { margin: 4pt 0; text-indent: 2em; }
p:has(> math) { text-indent: 0; }
blockquote { margin: 6pt 0; padding: 5pt 10pt; border-left: 3px solid #999;
             background: #f7f7f7; font-size: 10pt; }
blockquote p { text-indent: 0; }
ul, ol { margin: 4pt 0 4pt 0; padding-left: 2em; }
li { margin: 2pt 0; }
table { border-collapse: collapse; width: 100%; margin: 8pt 0; font-size: 9.5pt;
        page-break-inside: avoid; }
th, td { border: 1px solid #000; padding: 4pt 6pt; vertical-align: top; }
th { background: #ececec; font-family: "SimHei","黑体",sans-serif; font-weight: normal;
     text-align: center; }
/* 三线表风格：首末行加粗线 */
table tr:first-child th { border-top: 1.5pt solid #000; }
table tr:last-child td { border-bottom: 1.5pt solid #000; }
code { font-family: Consolas, "Courier New", monospace; font-size: 9.5pt;
       background: #f2f2f2; padding: 1pt 3pt; border-radius: 2pt; }
pre { background: #f7f7f7; border: 1px solid #ccc; padding: 6pt 8pt; margin: 6pt 0;
      overflow-x: hidden; white-space: pre-wrap; word-break: break-all;
      page-break-inside: avoid; }
pre code { background: none; padding: 0; font-size: 8.5pt; line-height: 1.35; }
math { font-size: 1.05em; }
math[display="block"] { display: block; text-align: center; margin: 8pt 0; }
hr { border: none; border-top: 1px solid #999; margin: 12pt 0; }
strong { font-weight: bold; }
.tex-fail { color: #a00; }
/* 打印时不显示外链地址 */
a { color: #000; text-decoration: none; }
"""

HTML_TPL = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>%(title)s</title>
<style>%(css)s</style>
</head><body>
%(body)s
</body></html>
"""


def build_pdf(md_path: str, pdf_path: str, title: str) -> None:
    with open(md_path, encoding="utf-8", errors="replace") as f:
        md_text = f.read()

    body = md_to_html(md_text)
    html = HTML_TPL % {"title": title, "css": CSS, "body": body}

    tmpdir = tempfile.mkdtemp(prefix="md2pdf_")
    html_path = os.path.join(tmpdir, "doc.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    profile = os.path.join(tmpdir, "edge_profile")
    uri = "file:///" + urllib.parse.quote(html_path.replace("\\", "/"))

    cmd = [
        EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
        "--user-data-dir=" + profile,
        "--virtual-time-budget=30000",
        "--print-to-pdf=" + os.path.abspath(pdf_path),
        uri,
    ]
    r = subprocess.run(cmd, capture_output=True, timeout=180)
    if not os.path.exists(pdf_path):
        raise RuntimeError("Edge 未生成 PDF：\n%s\n%s" % (
            r.stdout.decode("utf-8", "replace")[-800:],
            r.stderr.decode("utf-8", "replace")[-800:]))


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    md_path = sys.argv[1]
    title = os.path.splitext(os.path.basename(md_path))[0]
    pdf_path = os.path.splitext(md_path)[0] + ".pdf"
    args = sys.argv[2:]
    i = 0
    while i < len(args):
        if args[i] == "--title" and i + 1 < len(args):
            title = args[i + 1]; i += 2
        else:
            pdf_path = args[i]; i += 1

    build_pdf(md_path, pdf_path, title)
    print("PDF: %s  (%.1f KB)" % (pdf_path, os.path.getsize(pdf_path) / 1024))


if __name__ == "__main__":
    main()
