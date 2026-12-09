/* main.c —— 太阳能车电控主程序（标准库）
 *
 * 平台：STM32F103CBT6 @ 72 MHz（HSE 8 MHz × 9）
 * 库：ST 标准外设库（StdPeriph）
 *
 * 初始化顺序有讲究：
 *   bsp_init() 先把 SysTick 配好，后面的 bsp_delay_ms 才有意义；
 *   app_init() 会闪灯自检并给 SYN6288 发静音帧，耗时约 0.5 s。
 */
#include "stm32f10x.h"
#include "bsp.h"
#include "app.h"

int main(void)
{
    bsp_init();          /* 时钟 / GPIO / SPI1 / USART2 / SysTick */
    app_init();          /* 自检 + TTS 配置，之后进入待机 */

    while (1) {
        app_loop();
        bsp_delay_ms(1);
    }
}
