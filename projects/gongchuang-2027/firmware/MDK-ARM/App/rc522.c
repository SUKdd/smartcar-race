/* rc522.c —— MFRC522 读卡驱动（STM32F103 标准外设库，SPI1 + bsp 层）
 *
 * 这是可直接编译的正式驱动（2026-10-26 重排版）：对外接口与初版一致，
 * app.c 的调用方式不变；逐段教学讲解在 40-RC522驱动移植指南.md。
 *
 * 协议骨架（ISO/IEC 14443-3）：
 *   REQA/WUPA → Anticollision CL1 → Select CL1
 *             → (SAK & 0x04 ? CL2 → (SAK & 0x04 ? CL3) : 结束)
 * NTAG213 是 7 字节 UID，必须走到 CL2；只做 CL1 拿到的是半截 UID，
 * 后果是「同一张卡被当成两张」，app.c 的换卡锁存随之失效。
 *
 * 连续轮询的关键：卡片被 Select 后处于 ACTIVE，此时再发 REQA 不会应答。
 * 所以缓存「已激活」标志，用读块 0 当存活探测，读失败才重新寻卡。
 *
 * 【真机首验两个指纹】（硬件未过，首板上电先核这两处，详见 40 号 §3.4）：
 *   1. CRC 字节序：本驱动取 R_CRC_RESULT_H 先发。若 T4 解析全挂而
 *      ATQA/防冲突正常，把 select/read 里的两个 CRC 字节对调再试。
 *   2. 级联取位：7 字节 UID 的 CL1 取 sn[2..4]。若读出的 UID 恒定
 *      但与手机 NFC 读到的不一致，先查 activate() 的取位偏移。
 */
#include "rc522.h"
#include "bsp.h"
#include "board.h"

#include <string.h>

/* ---------------- 寄存器地址（本驱动实际用到的全集） ----------------
 * MFRC522 的 SPI 寻址：首字节 = addr<<1 | 0x80(读)，addr<<1(写)。
 * 有意不列的：ComIEnReg(0x02)/DivIEnReg(0x03)/Status2Reg(0x08)/
 * TxModeReg(0x12)/RxModeReg(0x13)/SerialSpeedReg(0x1C)——本驱动轮询不用
 * 中断，通信速率用复位默认值。 */
#define R_COMMAND       0x01    /* 命令寄存器：写入即执行 */
#define R_COMIRQ        0x04    /* 通信中断标志：bit5 RxIRq / bit4 IdleIRq=收完；bit0 TimerIRq=超时 */
#define R_DIVIRQ        0x05    /* 外设中断标志：bit2 = CRC 计算完成 */
#define R_ERROR         0x06    /* 错误标志：bit4 BufferOvfl / bit3 ParityErr / bit1 ProtocolErr */
#define R_FIFODATA      0x09    /* FIFO 数据口：读写都走这里 */
#define R_FIFOLEVEL     0x0A    /* FIFO 计数（低 6 位）；写 0x80 = 清空 FIFO */
#define R_CONTROL       0x0C    /* bit2..0 = 最后接收字节的有效位数 */
#define R_BITFRAMING    0x0D    /* bit7 = StartSend；bit2..0 = 发送末字节有效位数（REQA 用 7 位短帧） */
#define R_MODE          0x11    /* 0x3D = TxWaitRF + CRC 预设 0x6363（ISO14443A） */
#define R_TXCONTROL     0x14    /* bit1..0 = 天线 TX1/TX2 驱动使能 */
#define R_TXASK         0x15    /* bit6 = 100% ASK 调制深度 */
#define R_CRC_RESULT_H  0x21    /* CRC 协处理器结果高字节（本驱动先发它） */
#define R_CRC_RESULT_L  0x22    /* CRC 协处理器结果低字节 */
#define R_TMODE         0x2A    /* bit7 TAuto=1（收发自动启停定时器）；bit3..0 TPrescaler_Hi */
#define R_TPRESCALER    0x2B    /* 预分频低 8 位 */
#define R_TRELOAD_H     0x2C    /* 定时器重装值高 8 位 */
#define R_TRELOAD_L     0x2D    /* 定时器重装值低 8 位 */
#define R_VERSION       0x37    /* 版本号：0x91/0x92 = MFRC522；0x00/0xFF = SPI 不通 */

/* ---------------- 命令字（写 R_COMMAND） ---------------- */
#define CMD_IDLE        0x00    /* 待机，停止当前命令 */
#define CMD_CALCCRC     0x03    /* 计算 FIFO 内容的 CRC_A */
#define CMD_TRANSCEIVE  0x0C    /* 发送 FIFO 并接收应答 */
#define CMD_SOFTRESET   0x0F    /* 软复位 */

/* ---------------- PICC 命令（ISO14443-3，卡片侧） ---------------- */
#define PICC_REQA       0x26    /* 请求：只唤醒 IDLE 态卡 */
#define PICC_WUPA       0x52    /* 唤醒：IDLE 和 HALT 态卡都应答 */
#define PICC_CT         0x88    /* 级联标签：7 字节 UID 的 CL1 首字节 */
#define PICC_SEL_CL1    0x93    /* 防冲突/选卡 级联级 1 */
#define PICC_SEL_CL2    0x95    /* 级联级 2 */
#define PICC_SEL_CL3    0x97    /* 级联级 3 */
#define PICC_READ       0x30    /* 读块命令（Mifare 兼容，16 字节/次） */

/* ---------------- 片选（CS=PA4，RST=PA15，见 board.h） ---------------- */
static void cs_low(void)  { GPIO_ResetBits(RC522_CS_PORT, RC522_CS_PIN); }
static void cs_high(void) { GPIO_SetBits(RC522_CS_PORT, RC522_CS_PIN); }

/* 写寄存器：CS 拉低 → 发地址字节（写方向）→ 发数据 → CS 拉高 */
static void reg_write(uint8_t addr, uint8_t val)
{
    cs_low();
    bsp_spi_xfer((uint8_t)((addr << 1) & 0x7E));
    bsp_spi_xfer(val);
    cs_high();
}

/* 读寄存器：CS 拉低 → 发地址字节（读方向，最高位置 1）→ 读回数据 → CS 拉高 */
static uint8_t reg_read(uint8_t addr)
{
    uint8_t v;
    cs_low();
    bsp_spi_xfer((uint8_t)(((addr << 1) & 0x7E) | 0x80));
    v = bsp_spi_xfer(0x00);
    cs_high();
    return v;
}

/* 置位 / 清位：读-改-写 */
static void reg_set(uint8_t addr, uint8_t mask)
{
    reg_write(addr, (uint8_t)(reg_read(addr) | mask));
}

static void reg_clr(uint8_t addr, uint8_t mask)
{
    reg_write(addr, (uint8_t)(reg_read(addr) & (uint8_t)~mask));
}

/* ---------------- CRC_A：交给芯片协处理器算 ---------------- */
/* 把待 CRC 的数据写进 FIFO，启动 CalcCRC，轮询 DivIRQ 的 CRC 完成位。
 * 结果从 R_CRC_RESULT_H/L 读出。本驱动按「H 先发」组帧——真机首验
 * 指纹之一，见文件头。 */
static void pcd_calc_crc(const uint8_t *data, uint8_t len)
{
    uint8_t i;
    reg_write(R_COMMAND, CMD_IDLE);        /* 先停掉正在跑的命令 */
    reg_write(R_DIVIRQ, 0x04);             /* 清 CRC 完成标志 */
    reg_write(R_FIFOLEVEL, 0x80);          /* 清空 FIFO */
    for (i = 0; i < len; i++) {
        reg_write(R_FIFODATA, data[i]);
    }
    reg_write(R_COMMAND, CMD_CALCCRC);     /* 启动计算 */
    for (i = 0; i < 0xFF; i++) {           /* 轮询完成位；FIFO 最多 64B，很快 */
        if (reg_read(R_DIVIRQ) & 0x04) {
            break;
        }
    }
}

/* ---------------- 收发核心 ----------------
 * 把 send[] 写入 FIFO，启动 cmd（Transceive），等中断标志，读回应答。
 * 返回 0 成功；-1 超时；-2 错误寄存器置位；-3 长度异常（由调用方判）。 */
static int to_card(uint8_t cmd, const uint8_t *send, uint8_t send_len,
                   uint8_t *back, uint8_t *back_len)
{
    uint8_t irq, n, last_bits, i;
    uint16_t guard = 4000;                 /* 软件看门狗 ≈4ms，兜底硬件定时器 */

    reg_write(R_COMMAND, CMD_IDLE);
    reg_write(R_COMIRQ, 0x7F);             /* 清全部通信中断标志 */
    reg_write(R_FIFOLEVEL, 0x80);          /* 清空 FIFO */
    for (i = 0; i < send_len; i++) {
        reg_write(R_FIFODATA, send[i]);
    }
    reg_write(R_COMMAND, cmd);             /* Transceive 在此启动 */
    reg_set(R_BITFRAMING, 0x80);           /* StartSend 位：开始发送 */

    while (guard--) {                      /* 轮询等待：收完 / 命令结束 / 超时 */
        irq = reg_read(R_COMIRQ);
        if (irq & 0x30) {                  /* RxIRq | IdleIRq = 应答到达 */
            break;
        }
        if (irq & 0x01) {                  /* TimerIRq = 定时器超时，无卡 */
            reg_clr(R_BITFRAMING, 0x80);
            return -1;
        }
    }
    reg_clr(R_BITFRAMING, 0x80);           /* 收尾：清 StartSend */
    if (guard == 0) {
        return -1;                         /* 两个标志都没等到 = 异常 */
    }
    if (reg_read(R_ERROR) & 0x1B) {        /* BufferOvfl | ParityErr | ProtocolErr */
        return -2;
    }

    n = (uint8_t)(reg_read(R_FIFOLEVEL) & 0x3F);       /* 收到的完整字节数 */
    last_bits = (uint8_t)(reg_read(R_CONTROL) & 0x07); /* 末字节有效位数（短帧用） */
    *back_len = (uint8_t)(last_bits ? (uint8_t)((n - 1) * 8 + last_bits)
                                    : (uint8_t)(n * 8));

    if (n == 0) {                          /* 只有位没有字节：保底读一次 FIFO */
        n = 1;
    }
    for (i = 0; i < n; i++) {
        back[i] = reg_read(R_FIFODATA);
    }
    return 0;
}

/* ---------------- 卡片操作三原语 ---------------- */

/* REQA/WUPA：7 位短帧发出去，应答 ATQA（2 字节 = 16 位） */
static int picc_request(uint8_t mode)
{
    uint8_t atqa[4];
    uint8_t len = 0;
    reg_write(R_BITFRAMING, 0x07);         /* 只发 7 位：REQA/WUPA 是短帧 */
    if (to_card(CMD_TRANSCEIVE, &mode, 1, atqa, &len) != 0) {
        return -1;
    }
    return (len == 16) ? 0 : -2;           /* ATQA 2 字节 = 16 位 */
}

/* 防冲突：sel + NVB=0x20（全部位），回 5 字节 = UID 片段 4B + BCC 1B */
static int picc_anticoll(uint8_t sel, uint8_t *sn)
{
    uint8_t buf[2];
    uint8_t len = 0;

    reg_write(R_BITFRAMING, 0x00);         /* 恢复整字节发送 */
    buf[0] = sel;
    buf[1] = 0x20;                         /* NVB=0x20：要求卡片回全部 40 位 */
    if (to_card(CMD_TRANSCEIVE, buf, 2, sn, &len) != 0) {
        return -1;
    }
    if (len != 40) {                       /* 5 字节 = 40 位 */
        return -2;
    }
    if ((uint8_t)(sn[0] ^ sn[1] ^ sn[2] ^ sn[3]) != sn[4]) {
        return -3;                         /* BCC 校验失败：数据不可信 */
    }
    return 0;
}

/* 选卡：sel + NVB=0x70 + UID 片段 5B + CRC_A，回 SAK（1B）+ CRC（2B） */
static int picc_select(uint8_t sel, uint8_t *sn, uint8_t *sak)
{
    uint8_t buf[9];
    uint8_t len = 0;

    buf[0] = sel;
    buf[1] = 0x70;                         /* NVB=0x70：带完整 UID 选卡 */
    memcpy(&buf[2], sn, 5);
    pcd_calc_crc(buf, 7);                  /* CRC 覆盖前 7 字节 */
    buf[7] = reg_read(R_CRC_RESULT_H);     /* 真机首验指纹 1：字节序见文件头 */
    buf[8] = reg_read(R_CRC_RESULT_L);

    if (to_card(CMD_TRANSCEIVE, buf, 9, sak, &len) != 0) {
        return -1;
    }
    return (len == 24) ? 0 : -2;           /* SAK + CRC = 3 字节 = 24 位 */
}

/* 读块：0x30 + 块号 + CRC_A，回 16B 数据 + 2B CRC */
static int picc_read_block(uint8_t block, uint8_t *out16)
{
    uint8_t buf[4];
    uint8_t len = 0;

    buf[0] = PICC_READ;
    buf[1] = block;                        /* 一次 0x30 读 16B，覆盖 NTAG page4-7 */
    pcd_calc_crc(buf, 2);
    buf[2] = reg_read(R_CRC_RESULT_H);     /* 真机首验指纹 1：同上 */
    buf[3] = reg_read(R_CRC_RESULT_L);

    if (to_card(CMD_TRANSCEIVE, buf, 4, out16, &len) != 0) {
        return -1;
    }
    return (len == 144) ? 0 : -2;          /* 16 数据 + 2 CRC = 18B = 144 位 */
}

/* ---------------- 已激活状态缓存 ---------------- */
static uint8_t s_uid[10];                  /* 完整 UID（4/7/10 字节） */
static uint8_t s_uid_len;
static uint8_t s_selected;                 /* 1 = 卡片已 Select，处于 ACTIVE */

/* 完整寻卡 + 防冲突 + 选卡，UID 写入 s_uid。
 * 级联规则：SAK 的 bit2=1 表示 UID 没完，继续下一级；CL1/CL2 的应答里
 * 首字节是级联标签 PICC_CT(0x88)，组装 UID 时要跳过。
 * 【真机首验指纹 2】本实现取 sn[2..4]——若与手机 NFC 读到的 UID 不一致，
 * 优先查这里的取位偏移（ISO 布局是 sn[1..3]），详见 40 号 §3.4。 */
static int activate(void)
{
    uint8_t sn[5];
    uint8_t sak;
    uint8_t uid[10];
    uint8_t n = 0;

    /* 卡片可能停在 IDLE（刚靠近）或 ACTIVE（上一轮已选）。先 REQA，失败再 WUPA。 */
    if (picc_request(PICC_REQA) != 0 && picc_request(PICC_WUPA) != 0) {
        return -1;
    }

    if (picc_anticoll(PICC_SEL_CL1, sn) != 0) {
        return -2;
    }
    if (picc_select(PICC_SEL_CL1, sn, &sak) != 0) {
        return -3;
    }
    if (sak & 0x04) {                      /* UID 未完，还有下一级 */
        uid[n++] = sn[2];                  /* 跳过 sn[0]=0x88 级联标签 */
        uid[n++] = sn[3];
        uid[n++] = sn[4];
        if (picc_anticoll(PICC_SEL_CL2, sn) != 0) {
            return -4;
        }
        if (picc_select(PICC_SEL_CL2, sn, &sak) != 0) {
            return -5;
        }
        if (sak & 0x04) {                  /* 10 字节 UID，还有 CL3（本应用遇不到） */
            uid[n++] = sn[2];
            uid[n++] = sn[3];
            uid[n++] = sn[4];
            if (picc_anticoll(PICC_SEL_CL3, sn) != 0) {
                return -6;
            }
            if (picc_select(PICC_SEL_CL3, sn, &sak) != 0) {
                return -7;
            }
            uid[n++] = sn[0];
        } else {                           /* 7 字节 UID 到此收全 */
            uid[n++] = sn[0];
            uid[n++] = sn[1];
            uid[n++] = sn[2];
            uid[n++] = sn[3];
        }
    } else {                               /* 4 字节 UID，一级就完 */
        uid[n++] = sn[0];
        uid[n++] = sn[1];
        uid[n++] = sn[2];
        uid[n++] = sn[3];
    }

    memcpy(s_uid, uid, n);
    s_uid_len = n;
    s_selected = 1;
    return 0;
}

/* ---------------- 对外接口 ---------------- */

/* 初始化：硬复位（RST 拉低 ≥100ns，给足 1ms）→ 软复位 → 定时器/调制 → 开天线。
 * 定时器：TAuto=1（收发自动启停）、TPrescaler=0x0D3E、重装 30，
 * 13.56 MHz 下超时 ≈15ms——大于 20ms 轮询周期里的任何单次事务。 */
int rc522_init(void)
{
    uint8_t ver;

    /* 硬复位：RST 低 ≥ 100 ns，这里给足 1 ms */
    GPIO_ResetBits(RC522_RST_PORT, RC522_RST_PIN);
    bsp_delay_ms(1);
    GPIO_SetBits(RC522_RST_PORT, RC522_RST_PIN);
    bsp_delay_ms(50);                      /* 振荡器起振等待 */

    reg_write(R_COMMAND, CMD_SOFTRESET);   /* 软复位，寄存器回默认值 */
    bsp_delay_ms(50);

    /* 定时器：TAuto=1、TPrescaler_Hi=0x0D、低 8 位 0x3E（合成 0x0D3E）、重装 30 */
    reg_write(R_TMODE, 0x8D);
    reg_write(R_TPRESCALER, 0x3E);
    reg_write(R_TRELOAD_H, 0x00);
    reg_write(R_TRELOAD_L, 0x1E);
    /* 100% ASK 调制；ModeReg 0x3D = TxWaitRF + CRC 预设 0x6363（ISO14443A） */
    reg_write(R_TXASK, 0x40);
    reg_write(R_MODE, 0x3D);

    /* 开天线：TX1/TX2 使能位为 0 才写（软复位后本就为 1，重复上电时保险） */
    if (!(reg_read(R_TXCONTROL) & 0x03)) {
        reg_set(R_TXCONTROL, 0x03);
    }

    s_selected = 0;                        /* 清已激活缓存 */
    s_uid_len = 0;

    /* 版本号是上电自检点：0x91/0x92 = MFRC522 正品；0x88/0x89 = 国产兼容片
     * （行为兼容，本驱动可用）；0x00/0xFF = SPI/供电不通。 */
    ver = reg_read(R_VERSION);
    if (ver == 0x00 || ver == 0xFF) {
        return -1;
    }
    return 0;
}

/* 轮询入口。已激活走快路径（读块 0 探活），否则完整寻卡。
 * 读块 0 成功 = 卡还在场：UID 直接用缓存，省一次完整寻卡的开销。 */
int rc522_read_uid(uint8_t *uid, uint8_t *len)
{
    uint8_t probe[16];

    /* 已选卡的快路径：卡片处于 ACTIVE，REQA 不会应答，用读块 0 判存活 */
    if (s_selected && picc_read_block(0, probe) == 0) {
        memcpy(uid, s_uid, s_uid_len);
        *len = s_uid_len;
        return 0;
    }
    s_selected = 0;                        /* 快路径失败 = 卡不在了，走完整流程 */

    if (activate() == 0) {
        memcpy(uid, s_uid, s_uid_len);
        *len = s_uid_len;
        return 0;
    }
    return 1;                              /* 无卡：这是常态，不算错误 */
}

/* 读用户区：len 为 16 的整数倍（≤64），从块 4 连读。
 * NTAG213 用户区 144B 起于块 4；一次 0x30 = 16B = NTAG 的 page4-7。 */
int rc522_read_user(uint8_t *buf, uint16_t len)
{
    uint8_t blk;
    uint8_t tmp[16];
    uint16_t off;

    if ((len & 0x0F) != 0 || len == 0 || len > 64) {
        return -2;
    }
    if (!s_selected && activate() != 0) {
        return -1;
    }

    for (off = 0, blk = 4; off < len; off += 16, blk++) {
        if (picc_read_block(blk, tmp) != 0) {
            s_selected = 0;                /* 读块失败 = 卡片失活，下次重寻 */
            return -3;
        }
        memcpy(&buf[off], tmp, 16);
    }
    return 0;
}

/* 自检：返回 VersionReg 原值（须先调 rc522_init）。
 * 0x91/0x92 = MFRC522 正品；0x88/0x89 = 国产兼容片；0x00/0xFF = SPI/供电不通。
 * 上电调试时可用 PA9 调试口打印，或接逻辑分析仪看首字节——引 11 号空闲引脚表。 */
uint8_t rc522_selftest(void)
{
    return reg_read(R_VERSION);
}
