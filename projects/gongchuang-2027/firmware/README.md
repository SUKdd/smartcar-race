# firmware

电控固件骨架。平台 STM32F103 + HAL，SPI 读卡，UART 语音。

## 文件

| 文件 | 作用 |
|---|---|
| `board.h` | 引脚定义、时序参数、TTS 参数 |
| `app.c` / `app.h` | 主状态机：自检 → 待机 → 运行，读卡去抖与单次锁存 |
| `tag.c` / `tag.h` | 标签内容解析：NDEF 文本记录 / 裸文本，UTF-8 自动转 GB2312 |
| `tts_syn6288.c` | SYN6288 帧封装：合成、停止、音量、语速 |
| `utf8_to_gb2312.c` | 映射表，7296 条，按 UTF-8 升序，二分查找 |
| `utf8_to_gb2312.h` | 表声明与转换接口 |

`utf8_to_gb2312.c` 由 `../_gen_gb2312_table.py` 生成，不要手改。

## 需要自己补的三件事

RC522 驱动不在本目录，用现成库（淘宝模块配套资料或 GitHub 上的 rc522 通用移植版）。本代码只依赖三个函数，签名如下：

```c
int rc522_init(void);                              /* 0 = 成功 */
int rc522_read_uid(uint8_t *uid, uint8_t *len);    /* 0 = 读到卡，非 0 = 无卡 */
int rc522_read_user(uint8_t *buf, uint16_t len);   /* 读 page4 起的用户区，0 = 成功 */
```

在 `app.c` 顶部已用 `extern` 声明。若你的库函数名不同，改这三行声明即可，或者写三个薄封装。

另外两处要在 `main.c` 里接：

```c
/* 启动按钮中断：PC13/PA0 之类按实际接线改 */
void HAL_GPIO_EXTI_Callback(uint16_t pin) {
    if (pin == BTN_PIN) app_on_button_isr();
}

int main(void) {
    HAL_Init();
    SystemClock_Config();
    MX_GPIO_Init();
    MX_SPI1_Init();
    MX_USART2_UART_Init();
    app_init();                       /* 自检 + TTS 配置，约 0.5 s */
    while (1) {
        app_loop();
        HAL_Delay(1);
    }
}
```

## Flash 占用

映射表是 7296 × 5 字节，约 35.6 KB。加上 HAL 与业务逻辑，**C8T6（64 KB）会很紧，用 CBT6（128 KB）**，价格差 2 元。

如果必须用 C8T6，两个办法：

1. 只保留比赛可能用到的字。改 `_gen_gb2312_table.py`，加一个字表白名单，表能压到 1 KB 以内。
2. 现场标签如果确认按 GB2312 裸写，直接删掉映射表，走 `tag.c` 的直通分支。

## 调试

`_verify_firmware.py` 是这套解析逻辑的 Python 复现，用来验证映射表和 NDEF 解析：

```
python _verify_firmware.py
```

当前 19/19 通过，含三条路径：NDEF 无语言码、NDEF 带 `zh`、裸 GB2312。

脚本会打印可用的 NDEF 测试向量，例如「太阳」：

```
03 0B D1 01 07 54 00 E5 A4 AA E9 98 B3 FE 00 00 ...
```

用 ACR122U 或手机把这些字节写进空白 NTAG213，就能单测固件，不需要占场地。

## 参数调整

`board.h` 里三个值最容易需要改：

| 宏 | 默认 | 什么时候改 |
|---|---|---|
| `POLL_MS` | 20 | 读距太短读不到 → 降到 10，但 SPI 负载变大 |
| `ENTER_N` | 3 | 场上有邻近标签误触发 → 加到 5 |
| `LEAVE_N` | 10 | 播报被切断 → 加到 15，代价是 LED 晚灭 |

`LEAVE_N` 与播报时长直接相关，调之前先看 `05-电控方案.md` 第 5.4 节。
