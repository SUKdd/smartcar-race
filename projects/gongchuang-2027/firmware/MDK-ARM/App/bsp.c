/* bsp.c —— STM32F103 标准库板级初始化
 *
 * 时钟：HSE 8 MHz × 9 = 72 MHz（system_stm32f10x.c 里 SystemInit 完成）
 * SPI1：PA5 SCK / PA6 MISO / PA7 MOSI，4.5 MHz
 * USART2：PA2 TX / PA3 RX，9600 8N1
 * GPIO：PB0 LED / PB5 MOTOR / PB1 BUTTON(EXTI) / PA4 CS / PA15 RST（JTAG 已释放）
 */
#include "bsp.h"

static volatile uint32_t s_tick = 0;

/* SysTick 每 1 ms 进一次，由 main 里配置 */
void SysTick_Handler(void)
{
    s_tick++;
}

void bsp_delay_ms(uint32_t ms)
{
    uint32_t end = s_tick + ms;
    while ((int32_t)(end - s_tick) > 0) {
        __NOP();
    }
}

uint32_t bsp_tick(void)
{
    return s_tick;
}

/* ---------------- GPIO ---------------- */
static void gpio_init(void)
{
    GPIO_InitTypeDef g;
    EXTI_InitTypeDef e;

    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA | RCC_APB2Periph_GPIOB
                           | RCC_APB2Periph_AFIO, ENABLE);

    /* PA15 默认是 JTAG 的 JTDI，必须释放成普通 GPIO（RC522 RST 用）。
     * SWJ_CFG=010：关 JTAG、保留 SWD，不影响调试。 */
    GPIO_PinRemapConfig(GPIO_Remap_SWJ_JTAGDisable, ENABLE);

    /* LED PB0、MOTOR PB5：推挽输出，初始低 */
    g.GPIO_Mode  = GPIO_Mode_Out_PP;
    g.GPIO_Speed = GPIO_Speed_50MHz;
    g.GPIO_Pin   = LED_PIN;
    GPIO_Init(LED_PORT, &g);
    g.GPIO_Pin   = MOTOR_PIN;
    GPIO_Init(MOTOR_PORT, &g);
    GPIO_ResetBits(LED_PORT, LED_PIN);
    GPIO_ResetBits(MOTOR_PORT, MOTOR_PIN);

    /* BUTTON PB1：下拉输入 + 上升沿中断
     * 电路是 3V3 → 按钮 → PB1，10 kΩ 下拉，按下为高电平。 */
    g.GPIO_Mode = GPIO_Mode_IPD;
    g.GPIO_Pin  = BTN_PIN;
    GPIO_Init(BTN_PORT, &g);

    GPIO_EXTILineConfig(GPIO_PortSourceGPIOB, GPIO_PinSource1);
    e.EXTI_Line    = EXTI_Line1;
    e.EXTI_Mode    = EXTI_Mode_Interrupt;
    e.EXTI_Trigger = EXTI_Trigger_Rising;
    e.EXTI_LineCmd = ENABLE;
    EXTI_Init(&e);
    NVIC_SetPriority(EXTI1_IRQn, 2);
    NVIC_EnableIRQ(EXTI1_IRQn);

    /* RC522 CS PA4 / RST PA15：推挽输出，初始高 */
    g.GPIO_Mode = GPIO_Mode_Out_PP;
    g.GPIO_Pin  = RC522_CS_PIN;
    GPIO_Init(GPIOA, &g);
    g.GPIO_Pin  = RC522_RST_PIN;              /* PA15，已由上一步释放 JTAG */
    GPIO_Init(GPIOA, &g);
    GPIO_SetBits(GPIOA, RC522_CS_PIN | RC522_RST_PIN);
}

/* ---------------- SPI1 ---------------- */
static void spi_init(void)
{
    SPI_InitTypeDef  s;
    GPIO_InitTypeDef g;

    RCC_APB2PeriphClockCmd(RCC_APB2Periph_SPI1, ENABLE);

    /* PA5 SCK、PA7 MOSI：复用推挽 */
    g.GPIO_Mode  = GPIO_Mode_AF_PP;
    g.GPIO_Speed = GPIO_Speed_50MHz;
    g.GPIO_Pin   = GPIO_Pin_5 | GPIO_Pin_7;
    GPIO_Init(GPIOA, &g);

    /* PA6 MISO：浮空输入 */
    g.GPIO_Mode = GPIO_Mode_IN_FLOATING;
    g.GPIO_Pin  = GPIO_Pin_6;
    GPIO_Init(GPIOA, &g);

    SPI_I2S_DeInit(SPI1);
    s.SPI_Direction         = SPI_Direction_2Lines_FullDuplex;
    s.SPI_Mode              = SPI_Mode_Master;
    s.SPI_DataSize          = SPI_DataSize_8b;
    s.SPI_CPOL              = SPI_CPOL_Low;
    s.SPI_CPHA              = SPI_CPHA_1Edge;
    s.SPI_NSS               = SPI_NSS_Soft;
    s.SPI_BaudRatePrescaler = SPI_BaudRatePrescaler_16;   /* 72 / 16 = 4.5 MHz */
    s.SPI_FirstBit          = SPI_FirstBit_MSB;
    s.SPI_CRCPolynomial     = 7;
    SPI_Init(SPI1, &s);
    SPI_Cmd(SPI1, ENABLE);
}

uint8_t bsp_spi_xfer(uint8_t b)
{
    while (SPI_I2S_GetFlagStatus(SPI1, SPI_I2S_FLAG_TXE) == RESET) { }
    SPI_I2S_SendData(SPI1, b);
    while (SPI_I2S_GetFlagStatus(SPI1, SPI_I2S_FLAG_RXNE) == RESET) { }
    return (uint8_t)SPI_I2S_ReceiveData(SPI1);
}

/* ---------------- USART2 ---------------- */
static void uart_init(void)
{
    USART_InitTypeDef u;
    GPIO_InitTypeDef  g;

    RCC_APB1PeriphClockCmd(RCC_APB1Periph_USART2, ENABLE);

    /* PA2 TX：复用推挽 */
    g.GPIO_Mode  = GPIO_Mode_AF_PP;
    g.GPIO_Speed = GPIO_Speed_50MHz;
    g.GPIO_Pin   = GPIO_Pin_2;
    GPIO_Init(GPIOA, &g);

    /* PA3 RX：浮空输入 */
    g.GPIO_Mode = GPIO_Mode_IN_FLOATING;
    g.GPIO_Pin  = GPIO_Pin_3;
    GPIO_Init(GPIOA, &g);

    u.USART_BaudRate            = 9600;
    u.USART_WordLength          = USART_WordLength_8b;
    u.USART_StopBits            = USART_StopBits_1;
    u.USART_Parity              = USART_Parity_No;
    u.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
    u.USART_Mode                = USART_Mode_Tx | USART_Mode_Rx;
    USART_Init(USART2, &u);
    USART_Cmd(USART2, ENABLE);
}

void bsp_uart_send(const uint8_t *p, uint16_t n)
{
    uint16_t i;
    for (i = 0; i < n; i++) {
        while (USART_GetFlagStatus(USART2, USART_FLAG_TXE) == RESET) { }
        USART_SendData(USART2, p[i]);
    }
    while (USART_GetFlagStatus(USART2, USART_FLAG_TC) == RESET) { }
}

/* ---------------- 总入口 ---------------- */
void bsp_init(void)
{
    gpio_init();
    spi_init();
    uart_init();

    /* SysTick 1 ms 一次 */
    SystemCoreClockUpdate();
    if (SysTick_Config(SystemCoreClock / 1000)) {
        while (1) { }
    }
    NVIC_SetPriority(SysTick_IRQn, 3);
}

/* ---------------- EXTI1：启动按钮 ---------------- */
void EXTI1_IRQHandler(void)
{
    if (EXTI_GetITStatus(EXTI_Line1) != RESET) {
        extern void app_on_button_isr(void);
        app_on_button_isr();
        EXTI_ClearITPendingBit(EXTI_Line1);
    }
}
