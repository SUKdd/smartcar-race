/* 主逻辑：读卡 -> 点灯 -> 播报 的三段式状态机。
 *
 * 这一个文件决定了初赛 C1（标记，30 分）和 C3（播报，30 分）能不能拿满。
 * 判定要点来自命题与运行解析：
 *   成功 = 按规定顺序经过，LED 点亮且仅一次，离开后熄灭；播报内容正确且仅一次，离开后停止
 *   无效 = 点亮后未熄灭 / 点亮超过一次 / 播报超过一次 / 未播报
 * 所以核心是「一次通过只触发一次」，其余都是时序细节。
 */

#include "app.h"
#include "board.h"
#include "tag.h"
#include "tts_syn6288.h"

#include <string.h>

/* ---- RC522 驱动由外部库提供，这里只声明用到的三个 ---- */
extern int rc522_init(void);
extern int rc522_read_uid(uint8_t *uid, uint8_t *len);          /* 0=无卡 */
extern int rc522_read_user(uint8_t *buf, uint16_t len);         /* 0=成功 */

typedef enum {
    ST_SELFTEST = 0,
    ST_IDLE,
    ST_RUN,
} app_state_t;

static app_state_t state = ST_SELFTEST;

static struct {
    uint8_t uid[10];
    uint8_t uid_len;
    uint8_t present;     /* 当前处在读距内 */
    uint8_t latched;     /* 本次通过已触发过 */
    uint8_t enter_cnt;
    uint8_t leave_cnt;
} card;

#define RAW_LEN 64              /* NTAG213 用户区 144 字节，前 64 够放地名 */
static uint8_t raw[RAW_LEN];
static uint8_t ttsbuf[TAG_TEXT_MAX];

static volatile uint8_t btn_flag = 0;

void app_on_button_isr(void)
{
    btn_flag = 1;
}

static void led_on(void)
{
    HAL_GPIO_WritePin(LED_PORT, LED_PIN, GPIO_PIN_SET);
}

static void led_off(void)
{
    HAL_GPIO_WritePin(LED_PORT, LED_PIN, GPIO_PIN_RESET);
}

static void motor_on(void)
{
    HAL_GPIO_WritePin(MOTOR_PORT, MOTOR_PIN, GPIO_PIN_SET);
}

static void self_test(void)
{
    /* 闪两下表示正常。闪烁在裁判发令前完成，不占 15 秒启动余量。 */
    for (int i = 0; i < 2; i++) {
        led_on();
        HAL_Delay(120);
        led_off();
        HAL_Delay(120);
    }
    if (rc522_init() != 0) {
        /* 读卡器异常：闪 5 下长时间停，便于现场一眼看出 */
        for (int i = 0; i < 5; i++) {
            led_on();
            HAL_Delay(80);
            led_off();
            HAL_Delay(80);
        }
    }
}

static void on_enter(void)
{
    led_on();

    /* 只读前 64 字节用户区，地名放得下，且能在 200ms 窗口内读完 */
    if (rc522_read_user(raw, RAW_LEN) == 0) {
        int n = tag_extract_text(raw, RAW_LEN, ttsbuf);
        if (n > 0) {
            tts_speak(ttsbuf, (uint16_t)n);
        }
    }
}

static void on_leave(void)
{
    led_off();
    tts_stop();
}

static void poll_card(void)
{
    uint8_t uid[10];
    uint8_t len = 0;
    int got = (rc522_read_uid(uid, &len) == 0);

    if (got) {
        card.leave_cnt = 0;

        if (!card.present) {
            card.enter_cnt++;
            if (card.enter_cnt >= ENTER_N) {
                card.present = 1;
                card.enter_cnt = 0;

                /* 换了张卡才清锁存；同一张卡反复读不清 */
                if (len != card.uid_len || memcmp(uid, card.uid, len) != 0) {
                    memcpy(card.uid, uid, len);
                    card.uid_len = len;
                    card.latched = 0;
                }
                if (!card.latched) {
                    card.latched = 1;
                    on_enter();
                }
            }
        }
    } else {
        card.enter_cnt = 0;
        if (card.present) {
            card.leave_cnt++;
            if (card.leave_cnt >= LEAVE_N) {
                card.present = 0;
                card.latched = 0;
                card.leave_cnt = 0;
                on_leave();
            }
        }
    }
}

void app_init(void)
{
    led_off();
    memset(&card, 0, sizeof(card));
    self_test();
    tts_init();
    tts_config(TTS_VOLUME, TTS_SPEED);
    state = ST_IDLE;
}

void app_loop(void)
{
    static uint32_t last_poll = 0;

    if (state == ST_IDLE) {
        if (btn_flag) {
            btn_flag = 0;
            motor_on();
            state = ST_RUN;
        }
        return;
    }

    if (state != ST_RUN) {
        return;
    }

    uint32_t now = HAL_GetTick();
    if (now - last_poll >= POLL_MS) {
        last_poll = now;
        poll_card();
    }
}
