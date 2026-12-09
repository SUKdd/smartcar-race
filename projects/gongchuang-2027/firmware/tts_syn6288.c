/* SYN6288 串口驱动。
 *
 * 帧格式：0xFD | LenH | LenL | Cmd | Para | Data...
 *   Len = 数据区字节数 + 3（Cmd / Para / 编码格式 各占 1）
 *   Cmd 0x01 语音合成，Para 0x00=GB2312 0x01=GBK 0x02=UNICODE
 *   Cmd 0x02 停止合成
 *   Cmd 0x06 设置音量，Cmd 0x07 设置语速
 */

#include "board.h"
#include "tts_syn6288.h"

#include <string.h>

#define TTS_BUF 256

static uint8_t buf[TTS_BUF];

static void tts_send(const uint8_t *p, uint16_t n)
{
    HAL_UART_Transmit(&huart2, (uint8_t *)p, n, 200);
}

void tts_init(void)
{
    /* 上电先静音，避免上电瞬间的杂音干扰检录 */
    tts_stop();
}

void tts_config(uint8_t volume, uint8_t speed)
{
    uint8_t f[5];
    f[0] = 0xFD; f[1] = 0x00; f[2] = 0x03; f[3] = 0x06; f[4] = volume;
    tts_send(f, 5);
    HAL_Delay(10);

    f[3] = 0x07; f[4] = speed;
    tts_send(f, 5);
    HAL_Delay(10);
}

void tts_stop(void)
{
    uint8_t f[5] = { 0xFD, 0x00, 0x03, 0x02, 0x00 };
    tts_send(f, 5);
}

void tts_speak(const uint8_t *gb2312, uint16_t len)
{
    if (len == 0 || len > TTS_BUF - 6) {
        return;
    }
    tts_stop();
    HAL_Delay(5);

    uint16_t body = len + 3;
    buf[0] = 0xFD;
    buf[1] = (uint8_t)(body >> 8);
    buf[2] = (uint8_t)(body & 0xFF);
    buf[3] = 0x01;          /* 语音合成 */
    buf[4] = 0x00;          /* GB2312 */
    memcpy(buf + 5, gb2312, len);
    tts_send(buf, (uint16_t)(5 + len));
}
