import zipfile, re, os

src = r"C:/Users/SKDD.I5-14600KF-SKDD/OneDrive/Documents/xwechat_files/wxid_mep1eyaj0jz332_e79e/msg/file/2026-09/智能安全赛—智能驾驶赛(2).docx"
outdir = r"C:/Users/SKDD.I5-14600KF-SKDD/Desktop/workbuddy workspace/_smartcar_track"

z = zipfile.ZipFile(src)
xml = z.read("word/document.xml").decode("utf-8")

# find drawing extents (display size in EMU) paired with embed rIds
rels = z.read("word/_rels/document.xml.rels").decode("utf-8")
rid2file = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="(media/[^"]+)"', rels))

for m in re.finditer(r'<wp:extent cx="(\d+)" cy="(\d+)"/>.*?r:embed="(rId\d+)"', xml, re.S):
    cx, cy, rid = int(m.group(1)), int(m.group(2)), m.group(3)
    fname = rid2file.get(rid, "?")
    # EMU -> cm: 360000 EMU = 1 cm
    print(f"{rid} -> {fname}: {cx/360000:.2f}cm x {cy/360000:.2f}cm (px@96dpi {cx/9525:.0f}x{cy/9525:.0f})")

os.makedirs(outdir, exist_ok=True)
for n in z.namelist():
    if n.startswith("word/media/"):
        data = z.read(n)
        base = os.path.basename(n)
        with open(os.path.join(outdir, base), "wb") as f:
            f.write(data)
        print("saved", base, len(data))
