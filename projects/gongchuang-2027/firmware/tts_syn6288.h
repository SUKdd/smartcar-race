#ifndef TTS_SYN6288_H
#define TTS_SYN6288_H

#include <stdint.h>

/* SYN6288 串口 TTS。文本必须是 GB2312，不接受 UTF-8。 */

void tts_init(void);

/* 设置音量 0..10 与语速 0..5，init 之后调用一次即可 */
void tts_config(uint8_t volume, uint8_t speed);

/* 播报 GB2312 文本。调用前会先发停止，保证一次只说一段。 */
void tts_speak(const uint8_t *gb2312, uint16_t len);

/* 立即停止播报。离开标签时调用。 */
void tts_stop(void);

#endif
