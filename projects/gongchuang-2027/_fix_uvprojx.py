#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""把 solar_car.uvprojx 收尾成可编译的干净工程。

修掉从 DFP 示例继承来的四个问题：
  1. <mOS>1</mOS>          → 0（"Operating System" 选了 RTX，触发 Legacy Pack 报错）
  2. <Define>VECT_TAB_SRAM</Define> → STM32F10X_MD,USE_STDPERIPH_DRIVER
  3. <uC99>0</uC99>        → 1（tag.c 有块内声明和 for(int j...)）
  4. 输出目录 .\\RAM\\ 且不生成 hex → .\\Objects\\ .\\Listings\\ + 生成 hex
另外把 Flash 算法、SVD、寄存器头从 F107 改成 F103CB，并删掉多余的两个 target。
"""
import os, re, shutil
import xml.etree.ElementTree as ET

BASE = r"C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\firmware\MDK-ARM"
SRC = os.path.join(BASE, "solar_car.uvprojx")

PATCH = {
    "Flasher": None,
}


def load():
    raw = open(SRC, encoding="utf-8", errors="replace").read()
    raw = raw.replace(' xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"', "")
    raw = re.sub(r'\sxsi:noNamespaceSchemaLocation="[^"]*"', "", raw)
    return ET.fromstring(raw)


def set_text(root, tag, value, only_first=True):
    els = root.iter(tag)
    done = 0
    for el in els:
        el.text = value
        done += 1
        if only_first:
            break
    return done


def main():
    shutil.copy2(SRC, SRC + ".bak")
    root = load()

    # 只留第一个 target
    targets = root.find("./Targets")
    for t in list(targets)[1:]:
        targets.remove(t)
    tgt = root.find("./Targets/Target")
    tgt.find("TargetName").text = "solar_car"

    topt = tgt.find("TargetOption")
    common = topt.find("TargetCommonOption")
    armads = topt.find("TargetArmAds")
    misc = armads.find("ArmAdsMisc")
    cads = armads.find("Cads")

    # 1. 关掉 RTOS
    misc.find("mOS").text = "0"
    misc.find("RoSelD").text = "3"

    # 2. 设备相关路径改回 F103CB
    common.find("FlashDriverDll").text = (
        "UL2CM3(-S0 -C0 -P0 -FD20000000 -FC1000 -FN1 -FF0STM32F10x_128 "
        "-FS08000000 -FL020000 -FP0($$Device:STM32F103CB$Flash\\STM32F10x_128.FLM))")
    common.find("RegisterFile").text = "$$Device:STM32F103CB$Device\\Include\\stm32f10x.h"
    common.find("SFDFile").text = "$$Device:STM32F103CB$SVD\\STM32F103xx.svd"

    # 3. 输出目录
    common.find("OutputDirectory").text = ".\\Objects\\"
    common.find("ListingPath").text = ".\\Listings\\"
    common.find("CreateHexFile").text = "1"
    common.find("BrowseInformation").text = "0"
    common.find("CreateBatchFile").text = "1"

    # 4. C99 + 正确的宏
    cads.find("uC99").text = "1"
    vc = cads.find("VariousControls")
    vc.find("Define").text = "STM32F10X_MD,USE_STDPERIPH_DRIVER"
    vc.find("IncludePath").text = ".\\Core;.\\App;.\\Lib\\inc;.\\Lib\\cmsis"
    aads = armads.find("Aads").find("VariousControls")
    aads.find("Define").text = "STM32F10X_MD,USE_STDPERIPH_DRIVER"
    aads.find("IncludePath").text = ".\\Core;.\\App;.\\Lib\\inc;.\\Lib\\cmsis"

    # 5. 片上存储器布局：示例工程把 ROM 放在了 SRAM(0x20000000, 32K) 上（RAM 调试版），
    #    不改的话链接器只认那 32 KB 的 ROM，必然 L6406E "No space in execution regions"。
    ocm = misc.find("OnChipMemories")
    for tag in ("Ocm1", "Ocm2", "Ocm3", "Ocm4", "Ocm5", "Ocm6", "XRAM",
                "OCR_RVCT1", "OCR_RVCT2", "OCR_RVCT3", "OCR_RVCT4", "OCR_RVCT5",
                "OCR_RVCT6", "OCR_RVCT7", "OCR_RVCT8", "OCR_RVCT9", "OCR_RVCT10"):
        el = ocm.find(tag)
        if el is None:
            continue
        el.find("Type").text = "0"
        el.find("StartAddress").text = "0x0"
        el.find("Size").text = "0x0"
    irom = ocm.find("IROM")
    irom.find("Type").text = "1"
    irom.find("StartAddress").text = "0x8000000"
    irom.find("Size").text = "0x20000"
    iram = ocm.find("IRAM")
    iram.find("Type").text = "0"
    iram.find("StartAddress").text = "0x20000000"
    iram.find("Size").text = "0x5000"

    body = ET.tostring(root, encoding="unicode")
    body = body.replace("<Project>", '<Project xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
                                     'xsi:noNamespaceSchemaLocation="project_projx.xsd">', 1)
    body = '<?xml version="1.0" encoding="UTF-8" standalone="no" ?>\n' + body
    open(SRC, "w", encoding="utf-8").write(body)
    print("patched:", SRC)


if __name__ == "__main__":
    main()
