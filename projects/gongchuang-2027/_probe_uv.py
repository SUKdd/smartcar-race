#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""裁剪 uvprojx 定位触发 Legacy Pack 报错的字段。

在 MDK-ARM 目录下生成 solar_probe.uvprojx（相对路径可解析），逐个删除
TargetArmAds 的子节点，看哪一个消失后 RTOS 报错不再出现。
"""
import os, re, subprocess, shutil
import xml.etree.ElementTree as ET

BASE = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\firmware\MDK-ARM"
SRC = os.path.join(BASE, "solar_car.uvprojx")
PROBE = os.path.join(BASE, "solar_probe.uvprojx")
LOG = os.path.join(BASE, "probe.log")
UV4 = r"C:\Works\Single Chip\UV4\UV4.exe"


def load():
    raw = open(SRC, encoding="utf-8", errors="replace").read()
    raw = raw.replace(' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"', "")
    raw = re.sub(r'\sxsi:noNamespaceSchemaLocation="[^"]*"', "", raw)
    return ET.fromstring(raw)


def save(root):
    body = ET.tostring(root, encoding="unicode")
    body = body.replace("<Project>", '<Project xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
                                     'xsi:noNamespaceSchemaLocation="project_projx.xsd">', 1)
    body = '<?xml version="1.0" encoding="UTF-8" standalone="no" ?>\n' + body
    open(PROBE, "w", encoding="utf-8").write(body)


def topt(root):
    return root.find("./Targets/Target/TargetOption")


def build(name):
    if os.path.exists(LOG):
        os.remove(LOG)
    p = subprocess.run([UV4, "-b", "solar_probe.uvprojx", "-j0", "-o", "probe.log"],
                       cwd=BASE, capture_output=True)
    out = open(LOG, encoding="utf-8", errors="replace").read() if os.path.exists(LOG) else ""
    if "Legacy Pack" in out:
        flag = "RTOS-ERR"
    elif "0 Error(s)" in out:
        flag = "BUILD-OK"
    else:
        comp = len(re.findall(r"compiling ", out))
        err = re.search(r"-\s*(\d+) Error\(s\)", out)
        flag = f"COMPILED({comp}) ERR={err.group(1) if err else '?'}"
    print(f"{name:<24} rc={p.returncode:<3} {flag}")
    if "cannot open source" in out or "could not be opened" in out:
        print("    !! 源码路径未解析，结论不可用")
    return flag, out


def run_case(name, mutate):
    root = load()
    targets = root.find("./Targets")
    for t in list(targets)[1:]:
        targets.remove(t)
    mutate(root)
    save(root)
    return build(name)


def main():
    run_case("baseline", lambda r: None)

    def drop(tag):
        def _f(r):
            ta = topt(r).find("TargetArmAds")
            el = ta.find(tag)
            if el is not None:
                ta.remove(el)
        return _f

    for tag in ("ArmAdsMisc", "Cads", "Aads", "LDads"):
        run_case("drop-" + tag, drop(tag))


if __name__ == "__main__":
    main()
