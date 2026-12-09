#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""校验固件里的 GB2312 映射表与 tag.c 的解析逻辑（Python 复现）。

1. 解出 utf8_to_gb2312.c 里的表，验证升序（二分查找的前提）
2. 抽查汉字映射是否与 codecs 一致
3. 复现 tag_extract_text 的 NDEF / 裸文本两条路径，用真实字节串验证
"""
import os
import re

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
C_PATH = os.path.join(BASE_DIR, "firmware", "utf8_to_gb2312.c")

pat = re.compile(
    r"\{\{(0x[0-9A-F]{2}),(0x[0-9A-F]{2}),(0x[0-9A-F]{2})\},\{(0x[0-9A-F]{2}),(0x[0-9A-F]{2})\}\}"
)
rows = []
for m in pat.finditer(open(C_PATH, encoding="utf-8").read()):
    u = bytes(int(x, 16) for x in m.group(1, 2, 3))
    g = bytes(int(x, 16) for x in m.group(4, 5))
    rows.append((u, g))

print("表项 %d 条" % len(rows))

# 1. 升序检查
bad = 0
for i in range(1, len(rows)):
    if rows[i - 1][0] >= rows[i][0]:
        bad += 1
        if bad <= 3:
            print("  乱序: %r >= %r" % (rows[i - 1][0], rows[i][0]))
print("升序检查: %s" % ("通过" if bad == 0 else "失败 %d 处" % bad))

# 2. 抽查
sample = "太阳地球金星木星水星月球火星土星天王星海王星冥王星鸟神星妊神星谷神星阋神星小行星带柯伊伯带日球层顶甲烷湖冰下海洋"
miss = 0
for ch in sample:
    want = ch.encode("gb2312")
    got = next((g for u, g in rows if u == ch.encode("utf-8")), None)
    if got != want:
        miss += 1
        print("  映射错: %s 期望 %s 实得 %s" % (ch, want.hex(), got.hex() if got else "无"))
print("抽查 %d 字映射: %s" % (len(sample), "通过" if miss == 0 else "失败 %d" % miss))


# 3. 复现 tag_extract_text
def looks_utf8(s):
    i = 0
    n = len(s)
    while i < n:
        c = s[i]
        if c == 0:
            break
        if c < 0x80:
            i += 1
            continue
        if c & 0xE0 == 0xC0:
            k = 1
        elif c & 0xF0 == 0xE0:
            k = 2
        elif c & 0xF8 == 0xF0:
            k = 3
        else:
            return False
        if i + k >= n:
            return False
        for j in range(1, k + 1):
            if s[i + j] & 0xC0 != 0x80:
                return False
        i += k + 1
    return True


def find_in_table(u3):
    lo, hi = 0, len(rows) - 1
    while lo <= hi:
        mid = (lo + hi) >> 1
        if rows[mid][0] == u3:
            return rows[mid][1]
        if rows[mid][0] < u3:
            lo = mid + 1
        else:
            hi = mid - 1
    return None


def utf8_to_gb(s):
    out = b""
    i = 0
    while i < len(s):
        if s[i] == 0:
            break
        if s[i] < 0x80:
            out += s[i:i + 1]
            i += 1
            continue
        if i + 2 >= len(s) or (s[i] & 0xF0) != 0xE0:
            return None
        g = find_in_table(s[i:i + 3])
        if g is None:
            return None
        out += g
        i += 3
    return out


def ndef_find_text(raw):
    i = 0
    n = len(raw)
    while i < n:
        t = raw[i]
        i += 1
        if t == 0:
            continue
        if t == 0xFE:
            return None
        if i >= n:
            return None
        ln = raw[i]
        i += 1
        if ln == 0xFF:
            if i + 1 >= n:
                return None
            ln = (raw[i] << 8) | raw[i + 1]
            i += 2
        if t != 0x03:
            i += ln
            continue
        p, end = i, i + ln
        if p + 3 > end:
            return None
        hdr = raw[p]
        sr = bool(hdr & 0x10)
        il = bool(hdr & 0x08)
        type_len = raw[p + 1]
        if sr:
            plen = raw[p + 2]
            p += 3
        else:
            if p + 5 > end:
                return None
            plen = (raw[p + 2] << 24) | (raw[p + 3] << 16) | (raw[p + 4] << 8) | raw[p + 5]
            p += 6
        p += 1 if il else 0
        if p + type_len > end:
            return None
        is_text = type_len == 1 and raw[p] == ord("T")
        p += type_len
        if not is_text or p + plen > end or plen < 1:
            return None
        status = raw[p]
        lang_len = status & 0x3F
        if 1 + lang_len > plen:
            return None
        return raw[p + 1 + lang_len: p + plen]
    return None


def tag_extract(raw):
    txt = ndef_find_text(raw)
    if txt is not None:
        if not txt:
            return b""
        return utf8_to_gb(txt) if looks_utf8(txt) else txt
    ln = len(raw)
    while ln > 0 and raw[ln - 1] in (0x00, 0xFF):
        ln -= 1
    if ln <= 0:
        return b""
    body = raw[:ln]
    return utf8_to_gb(body) if looks_utf8(body) else body


def make_ndef(text, lang=""):
    """status byte: bit7=0 表示 UTF-8，低 6 位是语言码长度。带 zh 就是 0x02。"""
    payload = bytes([len(lang)]) + lang.encode("ascii") + text.encode("utf-8")
    rec = bytes([0xD1, 0x01, len(payload), ord("T")]) + payload
    tlv = bytes([0x03, len(rec)]) + rec + b"\xFE"
    return tlv + b"\x00" * (64 - len(tlv))


cases = []
for name in ["太阳", "金星", "谷神星", "阋神星", "日球层顶", "柯伊伯带"]:
    cases.append(("NDEF-无语言码 %s" % name, make_ndef(name, ""), name.encode("gb2312")))
    cases.append(("NDEF-zh %s" % name, make_ndef(name, "zh"), name.encode("gb2312")))
    cases.append(("裸GB2312 %s" % name, name.encode("gb2312") + b"\x00" * 20, name.encode("gb2312")))

cases.append(("空数据", b"\x00" * 64, b""))

print("\n解析用例:")
ok = 0
for label, raw, want in cases:
    got = tag_extract(raw)
    good = got == want
    ok += good
    print("  %-22s %s  期望 %s  实得 %s" % (
        label, "PASS" if good else "FAIL",
        want.hex() if want else "(空)", got.hex() if got is not None else "None"))
print("\n%d/%d 通过" % (ok, len(cases)))

print("\n可用的 NDEF 测试向量（贴到调试器里手推）:")
for name in ["太阳", "谷神星"]:
    d = make_ndef(name)
    print("  %s: %s" % (name, " ".join("%02X" % b for b in d[:20])))
