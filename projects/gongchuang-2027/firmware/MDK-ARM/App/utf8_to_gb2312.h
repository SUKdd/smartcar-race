#ifndef UTF8_TO_GB2312_H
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
