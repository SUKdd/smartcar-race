# MDK-ARM 工程（标准库版）

**状态：命令行编译通过，0 error 0 warning，已产出 `solar_car.hex`。**
`C:\Works\Single Chip\UV4\UV4.exe -b solar_car.uvprojx` 直接可复现。

```
Program Size: Code=9152  RO-data=36752  RW-data=56  ZI-data=2080
".\Objects\solar_car.axf" - 0 Error(s), 0 Warning(s).
```

Flash 占用 ≈ 44.8 KB（码表 35.6 KB + 逻辑），CBT6 的 128 KB 余量充足；RAM 2.1 KB / 20 KB。

---

## 代码：HAL 改标准库

本机没有任何 HAL 库（GitHub 上的 `STM32CubeF1` 是空壳，`Drivers` 目录 0 字节；官方完整包要 ST 账号），
但 Keil 的 `STM32F1xx_DFP` 自带完整**标准外设库**，所以改走标准库。

| 文件 | 改了什么 |
|---|---|
| `board.h` | `stm32f1xx_hal.h` → `stm32f10x.h`；`GPIO_PIN_x` → `GPIO_Pin_x` |
| `app.c` | `HAL_GPIO_WritePin` → `GPIO_SetBits/ResetBits`；`HAL_Delay` → `bsp_delay_ms`；`HAL_GetTick` → `bsp_tick` |
| `tts_syn6288.c` | `HAL_UART_Transmit` → `bsp_uart_send` |
| `bsp.c` / `bsp.h` | 新增：时钟、GPIO、SPI1、USART2、SysTick、EXTI1 |
| `main.c` | 新增：`bsp_init()` → `app_init()` → 主循环 |
| `rc522.c` / `rc522.h` | **新增**：MFRC522 驱动，见下 |
| `tag.c` / `utf8_to_gb2312.c` | 没动（纯算法） |

`HAL_` 零残留。

---

## 工程结构

```
MDK-ARM/
  Core/    main.c  system_stm32f10x.c  startup_stm32f10x_md.s
  App/     bsp.c app.c rc522.c tag.c tts_syn6288.c utf8_to_gb2312.c + 各头文件
  Lib/
    inc/   标准库 23 个头 + stm32f10x_conf.h
    src/   标准库 23 个源文件
    cmsis/ stm32f10x.h  system_stm32f10x.h  core_cm3.h 等 CMSIS 核心头
  Objects/ 编译产物（solar_car.axf / .hex）
  solar_car.uvprojx
```

工程配置：Device `STM32F103CB`、IROM 128 KB @0x08000000、IRAM 20 KB @0x20000000、
宏 `STM32F10X_MD,USE_STDPERIPH_DRIVER`、C99 打开、生成 hex。

---

## 之前卡住的原因（四个，都已修）

工程是从 Keil 自带示例改来的，带了一串 RAM 调试版的遗留配置。

**1. RTOS 报错，不是 `RoSelD` 而是 `<mOS>`。**

```
*** Target 'solar_car' uses RTOS support that is part of a Legacy Pack.
*** Build aborted.
```

Operating System 下拉框在 XML 里对应 `<TargetArmAds><ArmAdsMisc><mOS>`，不是 `RoSelD`
（`RoSelD` 两个示例工程都是 3，与 RTOS 无关）。`mOS=1` 即 RTX，改 0 后报错消失。

**2. C 代码预定义了 `VECT_TAB_SRAM`。** 示例是「程序跑在 RAM 里」的版本，这个宏会让
向量表指向 0x20000000，烧到 Flash 里必然起不来。改成 `STM32F10X_MD,USE_STDPERIPH_DRIVER`。

**3. 片上存储器布局把 ROM 放在了 SRAM 上。** `OnChipMemories/OCR_RVCT4` 是
`Type=1(ROM) @0x20000000, 32 KB`，链接器只认这 32 KB，于是报 30 个
`L6406E: No space in execution regions`。清空全部 OCR_RVCT*，IROM 设 0x08000000/128K。

**4. 缺 `stm32f10x_conf.h`。** 标准库在 `USE_STDPERIPH_DRIVER` 下会包含它，示例里有、
复制时漏了。已补在 `Lib/inc/`。

另外 `tag.c` 有块内声明和 `for (int j...)`，示例默认 C90，已把工程的 C99 打开（`<uC99>1</uC99>`）。

---

## RC522 驱动（新增，不再是缺口）

`App/rc522.c`，走 `bsp_spi_xfer()`，只暴露 `app.c` 需要的三个函数，返回 0 表示成功/有卡。

按 ISO/IEC 14443-3 做完整时序：`REQA/WUPA → Anticoll CL1 → Select CL1`，SAK 的 bit2
置位时继续 CL2/CL3。**NTAG213 是 7 字节 UID，只做 CL1 会拿到半截 UID**，同一张卡会被判成两张，
`app.c` 的换卡锁存随之失效。

连续轮询有个坑：卡片被 Select 后处于 ACTIVE，此时再发 REQA 不会应答。所以驱动缓存
「已激活」标志，用读块 0 当存活探测，读失败才重新寻卡——否则车压过标签的十几帧里只会认到第一帧。

用户区读块 4 起（NTAG213/215/216、MF1 用户区首块），`0x30` 命令带 CRC_A，
一次 16 字节，`RAW_LEN=64` 共读 4 块。

---

## 烧录（硬件做出来后）

`Options for Target → Debug`：选 **ST-Link Debugger**，`Settings → Port` 选 **SW**，
时钟 1.8 MHz 以内；`Flash Download` 页勾 **Reset and Run**。

芯片侧：SWD 四线 `3V3 / GND / SWDIO(PA13) / SWCLK(PA14)`，BOOT0 接地。
也可以不动 Keil，直接用 `STM32CubeProgrammer` 烧 `Objects/solar_car.hex`。

---

## 不接 RC522 的最小验证

把 `app.c` 的 `on_enter()` 临时改成固定播报，编译烧录后按启动键：
能听到声音说明电源、UART、喇叭全通；LED 亮灭说明 GPIO 正常。用来单独排硬件。
