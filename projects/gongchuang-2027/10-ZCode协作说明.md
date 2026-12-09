# 10 ZCode 协作说明

给使用者看，也顺便给 ZCode 看。

---

## 1 结论：能协作，但不是「我操作它」

查了本机：

| 项 | 结果 |
|---|---|
| ZCode 形态 | Electron 桌面应用，`C:\Program Files\ZCode\ZCode.exe` |
| 命令行入口 | **无**。`.zcode/cli` 是数据目录（agents/artifacts/db/exec/log/rollout），不是可执行文件 |
| 当前状态 | 正在运行（5 个进程） |
| 自带浏览器插件 | 有（`resources/glm/packages/browser-use-plugin`） |

**技术上还有一条路**：Electron 支持 `--remote-debugging-port`，重启 ZCode 带这个参数后，我能像操作 Edge 一样用 CDP 点它的界面。但代价是：会打断你当前的会话、UI 操作随版本变动易碎、每次都要重启。**不推荐**。

真正有效的协作接口是**文件**，而不是屏幕。

---

## 2 三种协作方式对比

| 方式 | 我的动作 | 你的动作 | 可靠性 |
|---|---|---|---|
| **A 文件级（推荐）** | 写文档、读 ZCode 改过的文件、复核 | 把任务交给 ZCode | 高 |
| B 提示词中转 | 写提示词 | 复制粘贴、把输出贴回来 | 中，慢 |
| C API 直连 | 直接调 GLM API | 提供 API key | 高，但那是「同模型交叉验证」，不是和 ZCode 对话 |
| D CDP 操作 UI | 重启 ZCode 带调试端口，点界面 | 接受会话中断 | 低，不建议 |

选 A。B 作为 A 不通时的兜底。

---

## 3 分工怎么切

两个 AI 同时改同一批文件必然冲突。按**产物类型**切，不按阶段切：

| 谁 | 负责 | 具体产物 |
|---|---|---|
| **我（WorkBuddy）** | 设计输入与验证 | `06` 电控报告、`08` 电源设计、`07` 料号清单、`_sim_boost.py` 仿真、参数计算、BOM、`09` 交接 |
| **ZCode（GLM5.3）** | 落地实现 | 立创 EDA 原理图与 PCB、固件代码实现、封装选型、打板文件 |

**边界规则**：

1. `06` 和 `08` 是**我的领地**。ZCode 发现问题不要直接改，写进 `工创/反馈-给WorkBuddy.md`，我改。
2. `firmware/` 和 `.epro`/`.eprj` 是**ZCode 的领地**。我不直接改，发现问题也写反馈文件。
3. 任何一方改了公共文件（`09`、`README`），在文件末尾加一行 `[修改者] [时间] [改了什么]`。

这样两边都不会互相踩。

---

## 4 给 ZCode 的启动提示词

第一次对话时整段粘过去。它读文件比读提示词更准，所以提示词的核心是「去读哪些文件」。

```
你接手一个电控 + 电源设计项目的落地实现部分。项目目录：
C:\Users\SKDD.I5-14600KF-SKDD\Desktop\workbuddy workspace\工创\

第一步，按顺序读这四个文件，不要跳：

1. 09-交接文档.md    —— 项目背景、文件地图、待办、环境坑。这份最重要
2. 06-电控详细设计报告.md —— 电控设计输入，850 行，含所有参数计算
3. 08-电源子系统设计.md   —— 电源四阶段路线、能量预算、降压表
4. 07-开源工程参考清单.md —— 立创上可复用的开源工程与实测 BOM

读完先别动手，用三句话向我复述：
- 这个比赛的评分重心在哪
- 当前最优先要解决的技术问题是什么
- 你认为哪些参数在出图前必须复核

我确认后再开始。

背景补充（文档里也有，但强调一下）：
- 这是 2027 工程实践赛道太阳能电动车，车跑 12.24m 限时 180s，
  途中 10 个标志点点灯 + 语音播报地名，感测器一律禁止，只能用读卡器。
- 你的分工是落地：立创 EDA 出图、PCB layout、固件代码实现。
- 设计文档（06/08）由另一个 AI 维护，你发现问题写到
  「反馈-给WorkBuddy.md」，不要直接改 06/08。
- 出图前必须复核的 5 条在 09 文档第 7 节末尾。

第一个技术判断请你先做：TPS61088 还是 TPS61030？
理由要基于两件事——电感 1µH 与 33µH 的实测差异（09 文档第 6 节），
以及决赛创新实践环节能不能用烙铁焊（QFN-20 需要热风枪，SOIC-8 不需要）。
```

---

## 5 如果需要我审 ZCode 的产物

把 ZCode 生成的原理图截图、PCB 截图、或导出的 BOM 表格放到：

```
工创/审查/    （我建好这个目录）
```

然后说一句「看审查目录」。我会做这几件事：

- 对照 `06` 的引脚分配核连接（SS 接 PA4、RC522 RST 接 PA15、USART2 是 PA2/PA3、VIN_ADC/I_ADC 是 PA0/PA1、I_ref PWM 是 PA8；PA15 需 AFIO 释放 JTAG）
- 检查 MPPT 限流注入 Rm 是不是 100 kΩ 起步（06 的 470 kΩ 已作废，见 13 §2.7；D1 方向必须单向）
- 检查启动按钮是不是与 MOS 栅极硬连（不经过固件）
- 检查超级电容组有没有 BW6101 均衡
- BOM 里的 LCSC 编号与 `07` 对账

---

## 6 我这边随时能做的

| 需求 | 我能给什么 |
|---|---|
| 某个参数要重新算 | 改 `_sim_boost.py` 或 `_curve.py` 跑一遍，给结果 |
| 换芯片后的外围重算 | 给电感/电容/分压的新值，附推导 |
| 找立创上的参考工程 | BrowserSkill 已配好，能直接抓 BOM（见 `09` 第 8 节） |
| 审图 / 审 BOM | 见第 5 节 |
| 固件逻辑核对 | `firmware/` 里的状态机与时序，我能对着 `06` 的 T1–T9 用例查 |

---

## 7 一句话

我管「算对」，它管「画对」；交接靠文件，不靠屏幕。有分歧就写进 `反馈-给WorkBuddy.md`，不用互相说服。

---

## 8 已打通：直接操作 ZCode（2026-10-25 实测）

前面第 1 节说不推荐 CDP 操作、建议走文件协作。**现已打通，两条路都可用**。

### 8.1 前提：必须人工启动 ZCode

沙箱不允许 AI 拉起 ZCode——`Popen` / `ShellExecuteW` / `cmd start` 三种方式全部秒退（进程 0，日志无新增，是创建阶段就被拦）。带不带 `--remote-debugging-port` 结果一样。

**必须人工双击**：桌面 `启动ZCode调试模式.bat`（内容见下），或 `Win+R` 跑：

```
"C:\Program Files\ZCode\ZCode.exe" --remote-debugging-port=9223
```

启动成功的标志是控制台出现：

```
DevTools listening on ws://127.0.0.1:9223/devtools/browser/...
```

**注意**：如果 ZCode 已经在运行，新参数会被单实例机制吞掉，必须先完全退出（托盘右键退出，不是点叉）再启动。

### 8.2 控制器：`_zcode_ctl.py`

```bash
python _zcode_ctl.py info              # 标题、URL、可编辑元素
python _zcode_ctl.py find              # 输入框位置与属性
python _zcode_ctl.py send "文字"        # 写入输入框（不发送）
python _zcode_ctl.py press Enter       # 回车提交
python _zcode_ctl.py read 1200         # 读最近 1200 字
python _zcode_ctl.py clear             # 清空输入框
python _zcode_ctl.py eval "<js>"       # 任意 JS
```

截图（要单独调）：

```python
from _zcode_ctl import WS, pick_page
ws = WS(pick_page()["webSocketDebuggerUrl"])
ws.call("Page.enable")
r = ws.call("Page.captureScreenshot", {"format": "png"})
open("shot.png", "wb").write(base64.b64decode(r["result"]["data"]))
```

### 8.3 三个技术细节

| 项 | 实现 |
|---|---|
| ZCode 形态 | Electron 41 / Chrome 146，渲染进程是 `file:///.../renderer/index.html` |
| 输入框 | **`contenteditable` 的 DIV**，不是 textarea。用 `Input.insertText` 写入，直接改 `innerHTML` 不触发 React 状态 |
| 发送 | `Input.dispatchKeyEvent` 发 Enter（rawKeyDown + char + keyUp）。界面没有独立发送按钮可点 |

`Input.insertText` 比模拟键盘输入可靠得多，中文一次进去，不会逐字触发输入法。

### 8.4 首次实测结果

发「测试：读到请回复OK」→ ZCode 回复「OK」，会话标题自动变成「测试消息回复请求」。

随后发正式任务提示词，GLM-5.3-Flash 读完 `09-交接文档.md`，准确复述了评分重心、P0 技术问题、五个必复核参数，并确认了分工边界。

### 8.5 什么时候用哪条路

| 场景 | 用 |
|---|---|
| 一次性派活、它自己读文件 | 文件协作（第 4 节），最稳 |
| 需要多轮对话、每轮看中间结果 | CDP 自动化，我直接读它的回复 |
| ZCode 正在跑、不想重启 | 只能文件协作 |

**CDP 的局限**：只能看到 DOM 里的文本，看不到思考过程的折叠内容；如果它渲染 canvas（比如 EDA 图）拿不到。所以审图仍要它导出截图到 `审查/` 目录。
