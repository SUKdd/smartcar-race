#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把新增源文件（rc522.c）加进 solar_car.uvprojx 的 App 组。"""
import os, re
import xml.etree.ElementTree as ET

SRC = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\firmware\MDK-ARM\solar_car.uvprojx"
NEW = "rc522.c"

raw = open(SRC, encoding="utf-8", errors="replace").read()
raw = raw.replace(' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"', "")
raw = re.sub(r'\sxsi:noNamespaceSchemaLocation="[^"]*"', "", raw)
root = ET.fromstring(raw)

groups = root.find("./Targets/Target/Groups")
app = None
for g in groups:
    if g.findtext("GroupName") == "App":
        app = g
        break

names = [f.findtext("FileName") for f in app.find("Files")]
if NEW in names:
    print("已存在，跳过")
else:
    f = ET.SubElement(app.find("Files"), "File")
    ET.SubElement(f, "FileName").text = NEW
    ET.SubElement(f, "FileType").text = "1"
    ET.SubElement(f, "FilePath").text = ".\\App\\" + NEW
    ET.SubElement(f, "FileOption").append(ET.Element("CommonProperty"))
    cp = f.find("FileOption/CommonProperty")
    ET.SubElement(cp, "IncludeInBuild").text = "1"
    ET.SubElement(cp, "AlwaysBuild").text = "1"
    ET.SubElement(cp, "NoCache").text = "0"
    print("added", NEW)

body = ET.tostring(root, encoding="unicode")
body = body.replace("<Project>", '<Project xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
                                 'xsi:noNamespaceSchemaLocation="project_projx.xsd">', 1)
body = '<?xml version="1.0" encoding="UTF-8" standalone="no" ?>\n' + body
open(SRC, "w", encoding="utf-8").write(body)
print("ok")
