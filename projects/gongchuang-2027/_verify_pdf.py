import fitz, json, re, os
res = json.load(open("_conv_result.json", encoding="utf-8"))
for r in res:
    md, pdf = r["md"], r["pdf"]
    print("=" * 60)
    print(md)
    if not os.path.exists(pdf):
        print("  PDF MISSING"); continue
    d = fitz.open(pdf)
    txt = "\n".join(pg.get_text() for pg in d)
    print("  pages:", d.page_count, "| chars:", len(txt), "| %.1f KB" % (os.path.getsize(pdf)/1024))
    for pat in [r"〔X", r"\frac", r"\$"]:
        n = len(re.findall(pat, txt))
        flag = "" if n == 0 else "   <-- inspect"
        print("  %-8s -> %d%s" % (pat, n, flag))
    # 与 md 源比对，判断是否为原文占位符
    src = open(r["pdf"].replace(".pdf", ".md"), encoding="utf-8", errors="replace").read()
    for pat in [r"〔X", r"\$"]:
        print("  [md src] %-6s -> %d" % (pat, len(re.findall(pat, src))))
    # 抽样 math 是否落到 MathML（汉字/字符正常）
    print("  head:", txt[:120].replace("\n", " | "))
