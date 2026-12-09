/* 标签内容解析。
 *
 * 现场标签由组委会写入，格式未知，可能是：
 *   1) 手机 NFC 工具写的 NDEF 文本记录，文本编码 UTF-8
 *   2) 读写器直接把 GB2312 写进用户区（裸文本）
 * 两种都要能吃。SYN6288 只认 GB2312，UTF-8 必须先转。
 */

#include "tag.h"
#include "utf8_to_gb2312.h"

#include <string.h>

/* 判断字节流是否符合 UTF-8 结构。GB2312 的续字节是 0x40..0xFE，
 * UTF-8 的续字节是 0x80..0xBF，这个差异足够区分。 */
static int looks_utf8(const uint8_t *s, int n)
{
    int i = 0;
    while (i < n) {
        uint8_t c = s[i];
        if (c == 0x00) {
            break;
        }
        if (c < 0x80) {
            i++;
            continue;
        }
        int k;
        if ((c & 0xE0) == 0xC0) {
            k = 1;
        } else if ((c & 0xF0) == 0xE0) {
            k = 2;
        } else if ((c & 0xF8) == 0xF0) {
            k = 3;
        } else {
            return 0;
        }
        if (i + k >= n) {
            return 0;
        }
        for (int j = 1; j <= k; j++) {
            if ((s[i + j] & 0xC0) != 0x80) {
                return 0;
            }
        }
        i += k + 1;
    }
    return 1;
}

/* 在 NDEF TLV 里找文本记录，返回文本起点与长度 */
static int ndef_find_text(const uint8_t *raw, int raw_len,
                          const uint8_t **txt, int *txt_len)
{
    int i = 0;
    while (i < raw_len) {
        uint8_t t = raw[i++];
        if (t == 0x00) {
            continue;
        }
        if (t == 0xFE) {
            return -1;
        }
        int len;
        if (i >= raw_len) {
            return -1;
        }
        len = raw[i++];
        if (len == 0xFF) {
            if (i + 1 >= raw_len) {
                return -1;
            }
            len = (raw[i] << 8) | raw[i + 1];
            i += 2;
        }
        if (t != 0x03) {
            i += len;
            continue;
        }

        /* NDEF 记录 */
        int p = i;
        int end = i + len;
        if (p + 3 > end) {
            return -1;
        }
        uint8_t hdr = raw[p];
        int sr = (hdr & 0x10) != 0;
        int il = (hdr & 0x08) != 0;
        int type_len = raw[p + 1];
        int plen;
        if (sr) {
            plen = raw[p + 2];
            p += 3;
        } else {
            if (p + 5 > end) {
                return -1;
            }
            plen = (raw[p + 2] << 24) | (raw[p + 3] << 16) |
                   (raw[p + 4] << 8) | raw[p + 5];
            p += 6;
        }
        p += il ? 1 : 0;          /* ID 长度字节，内容不需要 */
        if (p + type_len > end) {
            return -1;
        }
        int is_text = (type_len == 1 && raw[p] == 'T');
        p += type_len;
        if (!is_text) {
            return -1;            /* 不是文本记录，交给裸文本兜底 */
        }
        if (p + plen > end || plen < 1) {
            return -1;
        }
        uint8_t status = raw[p];
        int lang_len = status & 0x3F;
        if (1 + lang_len > plen) {
            return -1;
        }
        *txt = raw + p + 1 + lang_len;
        *txt_len = plen - 1 - lang_len;
        return 0;
    }
    return -1;
}

int tag_extract_text(const uint8_t *raw, int raw_len, uint8_t *out)
{
    const uint8_t *txt = 0;
    int len = 0;

    if (raw == 0 || raw_len <= 0) {
        return 0;
    }

    if (ndef_find_text(raw, raw_len, &txt, &len) == 0) {
        if (len <= 0) {
            return 0;
        }
        if (looks_utf8(txt, len)) {
            return utf8_to_gb2312(txt, len, out, TAG_TEXT_MAX);
        }
        if (len > TAG_TEXT_MAX) {
            len = TAG_TEXT_MAX;
        }
        memcpy(out, txt, len);
        return len;
    }

    /* 兜底：整段当裸文本，去掉尾部 0x00 填充 */
    len = raw_len;
    while (len > 0 && (raw[len - 1] == 0x00 || raw[len - 1] == 0xFF)) {
        len--;
    }
    if (len <= 0) {
        return 0;
    }
    if (looks_utf8(raw, len)) {
        return utf8_to_gb2312(raw, len, out, TAG_TEXT_MAX);
    }
    if (len > TAG_TEXT_MAX) {
        len = TAG_TEXT_MAX;
    }
    memcpy(out, raw, len);
    return len;
}

int utf8_to_gb2312(const uint8_t *in, int in_len, uint8_t *out, int out_max)
{
    int i = 0;
    int o = 0;
    while (i < in_len) {
        if (in[i] == 0x00) {
            break;
        }
        if (in[i] < 0x80) {
            if (o >= out_max) {
                return -1;
            }
            out[o++] = in[i++];
            continue;
        }
        if (i + 2 >= in_len || (in[i] & 0xF0) != 0xE0) {
            return -1;
        }
        int lo = 0;
        int hi = (int)g_u2g_count - 1;
        int found = -1;
        while (lo <= hi) {
            int mid = (lo + hi) >> 1;
            int c = memcmp(g_u2g_table[mid].u, in + i, 3);
            if (c == 0) {
                found = mid;
                break;
            }
            if (c < 0) {
                lo = mid + 1;
            } else {
                hi = mid - 1;
            }
        }
        if (found < 0) {
            return -1;
        }
        if (o + 2 > out_max) {
            return -1;
        }
        out[o++] = g_u2g_table[found].gb[0];
        out[o++] = g_u2g_table[found].gb[1];
        i += 3;
    }
    return o;
}
