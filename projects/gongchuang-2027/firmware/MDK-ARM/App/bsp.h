/* bsp.h —— 板级支持层（标准库版）
 *
 * 把原来散落在 app.c / tts_syn6288.c 里的 HAL 调用收拢到这里，
 * 应用层不再直接碰库。换库时只改这一个文件。
 */
#ifndef BSP_H
#define BSP_H

#include "stm32f10x.h"
#include "board.h"

void bsp_init(void);                        /* 时钟 + GPIO + SPI + UART */
void bsp_delay_ms(uint32_t ms);
uint32_t bsp_tick(void);                    /* 毫秒计数，等价 HAL_GetTick */

void bsp_uart_send(const uint8_t *p, uint16_t n);

/* SPI 单字节收发（RC522 驱动用） */
uint8_t bsp_spi_xfer(uint8_t b);

#endif
