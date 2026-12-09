#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成立创 EDA 专业版工程（.epro），只含板框与丝印。

.epcb 是行式文本，每行一个 JSON 数组，首元素为记录类型。
LAYER 段从现成工程照抄，几何用 LINE（layer 参数取 11=OUTLINE）。
"""
import json
import os
import zipfile

OUT = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\太阳能车电控板.epro"

# 板框：55 x 35 mm，mil 单位
W, H = 2165, 1378          # 55mm=2165mil, 35mm=1378mil
M = 100                    # 距原点留白

LAYERS = [
    (1, "TOP", "Top Layer", 3, "#ff0000", 1, "#7f0000", 0.4),
    (2, "BOTTOM", "Bottom Layer", 3, "#0000ff", 1, "#00007f", 0.4),
    (3, "TOP_SILK", "Top Silkscreen Layer", 3, "#ffcc00", 1, "#7f6600", 0.4),
    (4, "BOT_SILK", "Bottom Silkscreen Layer", 3, "#ffcc00", 1, "#7f6600", 0.4),
    (5, "TOP_SOLDER_MASK", "Top Solder Mask Layer", 3, "#9900ff", 1, "#4c0080", 0.4),
    (6, "BOT_SOLDER_MASK", "Bottom Solder Mask Layer", 3, "#9900ff", 1, "#4c0080", 0.4),
    (7, "TOP_PASTE_MASK", "Top Paste Mask Layer", 3, "#999999", 1, "#4c4c4c", 0.4),
    (8, "BOT_PASTE_MASK", "Bottom Paste Mask Layer", 3, "#999999", 1, "#4c4c4c", 0.4),
    (9, "TOP_ASSEMBLY", "Top Assembly Layer", 3, "#999999", 1, "#4c4c4c", 0.4),
    (10, "BOT_ASSEMBLY", "Bottom Assembly Layer", 3, "#999999", 1, "#4c4c4c", 0.4),
    (11, "OUTLINE", "Board Outline Layer", 3, "#ffffff", 1, "#7f7f7f", 0.4),
    (12, "MULTI", "Multi-Layer", 3, "#ffff00", 1, "#7f7f00", 0.4),
    (13, "DOCUMENT", "Document Layer", 3, "#999999", 1, "#4c4c4c", 0.4),
    (14, "MECHANICAL", "Mechanical Layer", 3, "#999999", 1, "#4c4c4c", 0.4),
    (47, "HOLE", "Hole Layer", 3, "#ffffff", 1, "#7f7f7f", 0.4),
    (48, "COMPONENT_SHAPE", "Component Shape Layer", 3, "#99ccff", 1, "#4c6680", 0.4),
    (49, "COMPONENT_MARKING", "Component Marking Layer", 3, "#99ccff", 1, "#4c6680", 0.4),
    (50, "PIN_SOLDERING", "Pin Soldering Layer", 3, "#999999", 1, "#4c4c4c", 0.4),
    (51, "PIN_FLOATING", "Pin Floating Layer", 3, "#999999", 1, "#4c4c4c", 0.4),
    (57, "OTHER", "Ratline Layer", 3, "#999999", 1, "#4c4c4c", 0.4),
]

recs = []
recs.append(["DOCTYPE", "PCB", "1.7"])
recs.append(["CANVAS", 0, 0, "mil", 5, 5, 5, 5, 5, 5, 2, 0, 5])
for L in LAYERS:
    recs.append(["LAYER"] + list(L))

# 板框：矩形四条边，layer=11
x0, y0 = M, -M
x1, y1 = M + W, -(M + H)
edges = [
    (x0, y0, x1, y0),
    (x1, y0, x1, y1),
    (x1, y1, x0, y1),
    (x0, y1, x0, y0),
]
for i, (ax, ay, bx, by) in enumerate(edges):
    recs.append(["LINE", "ol%d" % i, 0, "", 11, ax, ay, bx, by, 10, 0])

# 四角定位孔（圆，layer=12 MULTI）
for i, (cx, cy) in enumerate([(x0 + 150, y0 - 150), (x1 - 150, y0 - 150),
                             (x1 - 150, y1 + 150), (x0 + 150, y1 + 150)]):
    recs.append(["CIRCLE", "h%d" % i, 0, "", 12, cx, cy, 60, 60, 0, 0])

# 丝印文字：layer=3
texts = [
    ("SOLAR CAR CONTROLLER  V1.0", x0 + 120, y0 - 120, 60, 0),
    ("55 x 35 mm   4-LAYER", x0 + 120, y0 - 190, 42, 0),
    ("", 0, 0, 0, 0),
    ("[A] POWER / CHARGER", x0 + 120, y0 - 320, 50, 0),
    ("[B] MCU  STM32F103CBT6", x0 + 120, y0 - 420, 50, 0),
    ("[C] RC522  SPI", x0 + 120, y0 - 520, 50, 0),
    ("[D] SYN6288  UART", x0 + 120, y0 - 620, 50, 0),
    ("[E] LED + BUTTON", x0 + 120, y0 - 720, 50, 0),
    ("", 0, 0, 0, 0),
    ("J1  XT30  VBAT", x0 + 1400, y0 - 320, 42, 0),
    ("J2  SWD", x0 + 1400, y0 - 400, 42, 0),
    ("J3  UART", x0 + 1400, y0 - 480, 42, 0),
    ("J4  RC522", x0 + 1400, y0 - 560, 42, 0),
    ("J5  LED", x0 + 1400, y0 - 640, 42, 0),
    ("", 0, 0, 0, 0),
    ("C 2027 CHINA ENGINEERING PRACTICE", x0 + 120, y1 + 120, 42, 0),
]
for i, (txt, tx, ty, size, ang) in enumerate(texts):
    if not txt:
        continue
    recs.append(["STRING", "s%d" % i, 0, 3, tx, ty, txt, "微软雅黑", ang, size, 0, 0, 3, 0, 0, 0, 0, 0])

body = "\n".join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in recs) + "\n"

pcb_id = "a1b2c3d4e5f60718293a4b5c6d7e8f90"
sheet_id = "11223344556677889900aabbccddeeff"

project = {
    "schematics": [{
        "id": sheet_id, "name": "SCH_1", "sheets": [{"id": "1", "name": "1"}],
        "symbols": [], "devices": [], "wires": [], "sheetsCount": 1,
    }],
    "pcbs": [{
        "id": pcb_id, "name": "PCB_1", "sheets": [{"id": "1", "name": "1"}],
        "boards": [], "layers": 4,
    }],
    "panels": [],
    "symbols": [],
    "footprints": [],
    "devices": [],
    "boards": [{"id": pcb_id, "name": "PCB_1"}],
    "config": {"unit": "mil", "title": "太阳能车电控板"},
}

with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("SHEET/", "")
    z.writestr("INSTANCE/", "")
    z.writestr("SYMBOL/", "")
    z.writestr("PCB/", "")
    z.writestr("FOOTPRINT/", "")
    z.writestr("POUR/", "")
    z.writestr("PANEL/", "")
    z.writestr("BLOB/", "")
    z.writestr("FONT/", "")
    z.writestr("PCB/%s.epcb" % pcb_id, body.encode("utf-8"))
    z.writestr("project.json", json.dumps(project, ensure_ascii=False, indent=2).encode("utf-8"))

print("生成:", OUT, "%.1f KB" % (os.path.getsize(OUT)/1024))
print("记录数:", len(recs))
