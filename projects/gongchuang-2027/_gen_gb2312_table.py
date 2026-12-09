#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""生成 UTF-8(中日韩) -> GB2312 查找表，供 STM32 固件把 NDEF 文本转成 SYN6288 能读的编码。

输出 firmware/utf8_to_gb2312.c。表按 UTF-8 三字节升序排列，固件里二分查找。
"""
import os

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "firmware")
os.makedirs(OUT_DIR, exist_ok=True)

rows = []
for hi in range(0xA1, 0xFF):
    for lo in range(0xA1, 0xFF):
        raw = bytes([hi, lo])
        try:
            ch = raw.decode("gb2312")
        except UnicodeDecodeError:
            continue
        b = ch.encode("utf-8")
        if len(b) != 3:          # 只收汉字与全角符号（UTF-8 三字节）
            continue
        rows.append((b[0], b[1], b[2], hi, lo))

rows.sort()
print("表项 %d 条，约 %.1f KB" % (len(rows), len(rows) * 5 / 1024.0))

lines = [
    "/* 自动生成，勿手改。生成脚本: _gen_gb2312_table.py",
    " * UTF-8 三字节 -> GB2312 双字节，按 UTF-8 升序排列，供二分查找。 */",
    '#include "utf8_to_gb2312.h"',
    "",
    "const u2g_entry_t g_u2g_table[] = {",
]
for u0, u1, u2, g0, g1 in rows:
    lines.append("    {{0x%02X,0x%02X,0x%02X},{0x%02X,0x%02X}}," % (u0, u1, u2, g0, g1))
lines.append("};")
lines.append("")
lines.append("const unsigned int g_u2g_count = %d;" % len(rows))
lines.append("")

p = os.path.join(OUT_DIR, "utf8_to_gb2312.c")
with open(p, "w", encoding="utf-8") as f:
    f.write("\n".join(lines))
print("wrote", p, "%.1f KB" % (os.path.getsize(p) / 1024.0))

h = """#ifndef UTF8_TO_GB2312_H
#define UTF8_TO_GB2312_H

#include <stdint.h>

typedef struct {
    uint8_t  u[3];
    uint8_t  gb[2];
} u2g_entry_t;

extern const u2g_entry_t g_u2g_table[];
extern const unsigned int g_u2g_count;

/* 把 UTF-8 串转成 GB2312，返回写入 out 的字节数；-1 表示含无法映射的字符。
 * out 至少留 utf8_len * 2 字节。 */
int utf8_to_gb2312(const uint8_t *in, int in_len, uint8_t *out, int out_max);

#endif
"""
p = os.path.join(OUT_DIR, "utf8_to_gb2312.h")
with open(p, "w", encoding="utf-8") as f:
    f.write(h)
print("wrote", p)
