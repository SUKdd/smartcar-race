#ifndef BOARD_H
#define BOARD_H

#include "stm32f1xx_hal.h"

/* ---------- 引脚分配（STM32F103CBT6 + 标准库/HAL） ----------
 * SPI1  RC522 : SCK=PA5  MISO=PA6  MOSI=PA7  CS=PA4  RST=PA1
 * USART2 SYN6288 : TX=PA2  RX=PA3
 * LED    : PB0  经 S8050 驱动，顶部唯一的红色 Phi8 灯
 * BUTTON : PB1  下拉输入，接 3V3 边沿中断
 * MOTOR  : PB5  驱动 MOS 栅极，硬件直连按钮，固件只记录状态
 */

#define LED_PORT        GPIOB
#define LED_PIN         GPIO_PIN_0

#define BTN_PORT        GPIOB
#define BTN_PIN         GPIO_PIN_1

#define MOTOR_PORT      GPIOB
#define MOTOR_PIN       GPIO_PIN_5

#define RC522_CS_PORT   GPIOA
#define RC522_CS_PIN    GPIO_PIN_4
#define RC522_RST_PORT  GPIOA
#define RC522_RST_PIN   GPIO_PIN_1

/* ---------- 时序参数 ---------- */
#define POLL_MS         20      /* RC522 轮询周期 */
#define ENTER_N         3       /* 连续读到 N 次判定进入，3*20=60ms */
#define LEAVE_N         10      /* 连续读不到 N 次判定离开，10*20=200ms */

/* ---------- TTS 参数 ---------- */
#define TTS_VOLUME      9       /* 0..10，现场噪声大就拉满 */
#define TTS_SPEED       4       /* 0..5，语速偏快，保证离开前播完 */

/* ---------- 硬件句柄（main.c 里定义） ---------- */
extern SPI_HandleTypeDef  hspi1;
extern UART_HandleTypeDef huart2;

#endif
