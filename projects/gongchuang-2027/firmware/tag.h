#ifndef TAG_H
#define TAG_H

#include <stdint.h>

#define TAG_TEXT_MAX 96

/* 从 NTAG213 用户区原始数据里取出待播报文本，统一转成 GB2312。
 *
 * raw / raw_len : RC522 读到的用户区（从 page 4 起）
 * out           : 输出缓冲，调用方保证 TAG_TEXT_MAX 字节
 *
 * 返回 GB2312 字节数；0 表示无文本；-1 表示无法解析（含非 GB2312 可映射字符）。
 *
 * 解析顺序：NDEF 文本记录 -> 裸文本；编码判断：UTF-8 自动转 GB2312，否则按 GB2312 直通。
 */
int tag_extract_text(const uint8_t *raw, int raw_len, uint8_t *out);

#endif
