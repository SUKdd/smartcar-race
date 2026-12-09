#ifndef APP_H
#define APP_H

void app_init(void);                 /* 自检 + TTS 配置，之后进入待机 */
void app_loop(void);                 /* 主循环里反复调用 */
void app_on_button_isr(void);        /* 启动按钮中断里调用 */

#endif
