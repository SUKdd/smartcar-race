import zipfile, re, os, urllib.request, json

src = r"C:/Users/SKDD.I5-14600KF-SKDD/OneDrive/Documents/xwechat_files/wxid_mep1eyaj0jz332_e79e/msg/file/2026-09/智能安全赛—智能驾驶赛(2).docx"
outdir = r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track"

z = zipfile.ZipFile(src)
xml = z.read("word/document.xml").decode("utf-8")

# extract paragraph texts
paras = re.findall(r"<w:p[ >].*?</w:p>", xml, re.S)
lines = []
for p in paras:
    texts = re.findall(r"<w:t[^>]*>(.*?)</w:t>", p, re.S)
    t = "".join(texts)
    t = t.replace("&amp;","&").replace("&lt;","<").replace("&gt;",">").replace("&quot;",'"').replace("&apos;","'")
    if t.strip():
        lines.append(t)
full = "\n".join(lines)
with open(os.path.join(outdir,"full_text.txt"),"w",encoding="utf-8") as f:
    f.write(full)
print(full)
print("=== MEDIA FILES ===")
for n in z.namelist():
    if n.startswith("word/media/"):
        info = z.getinfo(n)
        print(n, info.file_size)
