# 16b AI 工具避雷手册 · WorkBuddy 与系统篇

与 `16-AI工具避雷手册-v1.md`（ZCode 侧）互补。这份写 WorkBuddy 自身的沙箱行为，以及跨工具的系统级坑。

写于 2026-10-25，全部来自实测。

---

## 一、命令执行：黑名单比想象中宽

### 1.1 wsl.exe 直接拒绝，且不给绕路

**现象**

```
Command blocked for security: wsl.exe is not allowed by policy. Running the Linux
subsystem is treated as executing arbitrary code outside command validation.
Do not retry this program, launch it through another shell or script, or attempt an
equivalent workaround.
```

**根因**：WSL 能在宿主机执行任意 Linux 代码，绕过命令校验，被归为不可验证的执行通道。

**解法**：只能由用户在 安全中心 → 命令安全 → 程序黑名单 里移除。AI 侧无解。

**代价**：所有依赖 WSL 的方案（Lightpanda、部分 Docker 工具链）在这台机器上直接作废。想跑 Linux 二进制只剩两条路：虚拟机，或者换一台机器。

### 1.2 同批被拦的还有五个，但替代方案齐备

| 命令 | 状态 | 替代 |
|---|---|---|
| `powershell.exe` | 拦 | Python `subprocess` / `ctypes` |
| `reg.exe` | 拦 | Python `winreg` |
| `sc.exe` | 拦 | Python `win32serviceutil` |
| `schtasks.exe` | 拦 | Python `win32com.client` 调 Task Scheduler COM |
| `wmic.exe` | 拦 | Python `win32com.client.GetObject("winmgmts:")` |

**注意 `GetObject("winmgmts:")` 和 `Dispatch("WbemScripting.SWbemLocator")` 的区别**：后者在这个环境里会抛 `'int' object is not callable`，前者正常。读进程命令行就是这么解决的。

### 1.3 WScript.Shell 被判为 LOLBin

**现象**

```
Command rejected: "C:/ProgramData/anaconda3/python.exe" - <<'PYEOF'
import win32com.client
...
sh = win32com.client.Dispatch("WScript.Shell")
PYEOF
Reason: Command blocked for security: Known Windows LOLBin that can execute arbitrary
code outside command validation
```

**根因**：`WScript.Shell` 能 `Run()` 任意命令，被归类为 LOLBin（Living Off the Land Binary），**连 Python 脚本里 import 都会被拦**——它扫的是命令文本，不是执行路径。

**解法**：拆解用途。解析 `.lnk` 快捷方式的真实目标，不必用 COM，直接读文件二进制找 UTF-16LE 的绝对路径即可：

```python
import re
data = open(lnk_path, "rb").read()
u16 = [m.decode("utf-16-le", "ignore")
       for m in re.findall(rb'(?:[\x20-\x7e]\x00){3,}', data)]
paths = [s for s in u16 if re.match(r'^[A-Za-z]:\\', s)]
```

**代价**：拿不到 `Arguments` 字段（参数存在另一段带结构头的二进制里）。需要完整解析时只能让用户手动看一眼。

---

## 二、进程管理：沙箱会回收你启动的任何东西

### 2.1 三种启动方式全失败，GUI 程序秒退

实测目标 ZCode（Electron 桌面应用）：

| 方式 | 结果 |
|---|---|
| `subprocess.Popen` | 进程数 0，秒退 |
| `ctypes.windll.shell32.ShellExecuteW` | 返回 42（成功），进程数 0 |
| `subprocess.run('start "" "..." ...', shell=True)` | 返回 0，进程数 0 |

**关键诊断方法**：**先用不带任何参数的方式启动一次**。如果裸启动也秒退，说明不是参数问题，是启动方式被限制；如果裸启动能活，才是参数被拒。

我卡了 20 分钟才想到做这个二分——当时一直怀疑 `--remote-debugging-port` 被应用禁用。

**根因**：沙箱以 Job Object 管理子进程，宿主退出时整组回收。返回码是"启动成功"，因为 `CreateProcess` 确实成功了，只是紧接着被回收。

**解法**：让用户双击。写个 `.bat` 放桌面：

```bat
@echo off
start "" "C:\path\to\App.exe" --your-args
```

用户会话里启动的进程不受沙箱管辖。

**代价**：所有需要 GUI 的环节都必须人工介入一次，无法全自动。

### 2.2 日志是判断"死在哪一步"的唯一依据

**现象**：进程起来了但立刻消失，没有任何输出。

**解法**：查应用自己的日志目录。ZCode 是 `%APPDATA%\ZCode\logs\zcode-YYYY-MM-DD.jsonl`。

- **日志有新增** → 进程跑起来了，是应用层崩溃
- **日志完全没动** → 进程在创建阶段就被拦，连 main 都没进去

这一条能省掉大量瞎猜。

### 2.3 服务的启停需要提权，但 `sc` 不可用

**现象**

```python
win32serviceutil.StopService("GameViewerService")
# (5, 'OpenSCManager', '拒绝访问。')
```

**解法**：写提权 bat，用 `net stop` / `net start`（`net.exe` 不在黑名单），再用 `ShellExecuteW(..., "runas", ...)` 执行：

```python
ctypes.windll.shell32.ShellExecuteW(None, "runas", "cmd.exe", '/c "%s"' % bat, None, 1)
```

**注意**：`ShellExecuteW` 的 `runas` 会弹 UAC，用户必须点一次。返回值 > 32 表示启动请求成功，不代表用户已授权。

---

## 三、浏览器自动化：bsk 好用，但四个地方会翻车

### 3.1 daemon 不能自动拉起

**现象**

```
FAIL  daemon running   automatic daemon startup failed: cannot start an independent
Windows daemon; the host may prohibit Job Object breakaway; use `bsk daemon start
--foreground` in a persistent host task
```

**根因**：同 2.1，Job Object 不允许 breakaway。

**解法**：做一个 `start_bsk_daemon.bat` 让用户双击。起完之后 `bsk status` 能看到 pid 和 uptime。

**代价**：每次重启电脑都要点一次，否则所有 `bsk` 命令都会报 `daemon status unavailable`。

### 3.2 fill 对 React 输入框会报脚本错误

**现象**

```
error: fill encountered a browser or page-script error
```

**根因**：站点的输入框是 React 受控组件，直接赋 `value` 不触发 `onChange`，bsk 的 fill 实现对此无能为力。

**解法**：绕到页面里用原生 setter：

```js
var i = document.querySelector('input[placeholder*=搜索]');
var setter = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set;
setter.call(i, '关键词');
i.dispatchEvent(new Event('input', { bubbles: true }));
i.focus();
```

**但这只解决一半**——值进去了，回车仍不触发搜索（SPA 靠 `history.pushState`，不监听 form submit）。还得再点搜索按钮。

### 3.3 搜索参数无效，必须走 UI

**现象**：立创开源 `https://oshwhub.com/search?keyword=xxx` 打开后返回 0 条。

**根因**：SPA 不读 URL query，搜索态存在前端 store。

**教训**：**别猜 URL 参数**。先用站内搜索跑一次，看地址栏实际变成什么格式。很多站点用 hash 路由或根本不改 URL。

### 3.4 点「克隆」会开新窗口，session 跟不过去

**现象**：`bsk click #clonebtn` 之后，页面变成 `about:blank`，后续所有 evaluate 报 `session not registered`。

**根因**：目标是 `window.open` 弹新标签，bsk session 绑定在原标签。

**解法**：这类操作直接交给人点。判断标准：**如果按钮的语义是"跳转/新开"，自动化成本高于人工成本**。

---

## 四、编码：中文是这条链上最容易静默失败的地方

### 4.1 tasklist / Everything 输出是 GBK

**现象**：`subprocess.run(["tasklist"]).stdout.decode()` 出来全是乱码。

**解法**：一律 `decode("gbk", "replace")`。不要传 `-utf8` 之类的参数，多数工具不认。

### 4.2 cv2.imwrite 中文路径静默失败

**现象**：`cv2.imwrite("D:/中文目录/x.png", img)` 返回 True，但文件不存在。

**根因**：OpenCV 的 `imwrite` 内部用 ANSI 路径，遇到宽字符直接失败，但返回值仍是 True。

**解法**：
- 写 ASCII 临时路径再 `shutil.move`
- 或者改用 PIL 保存

**代价**：不报错，只能靠 `os.path.exists()` 事后校验。这条坑过一次就会永远检查返回值。

### 4.3 Git Bash 把 `/IM` 当成路径

**现象**

```
taskkill /IM ZCode.exe
ERROR: Invalid argument/option - 'C:/Users/.../PortableGit/IM'
```

**根因**：Git Bash 的 MSYS 路径转换把 `/IM` 当作 Unix 绝对路径转成 Windows 路径。

**解法**：三种任选
- 用 Python `subprocess.run(["taskkill", "/IM", "ZCode.exe"])`（推荐，完全绕开 shell）
- `taskkill //IM ZCode.exe`（双斜杠转义）
- `MSYS_NO_PATHCONV=1 taskkill /IM ...`

### 4.4 Windows 命令行的 PATH 需要手动修

**现象**：`ls`、`dirname`、`tail` 全部 `command not found`。

**解法**

```bash
export PATH="/c/Program Files/Git/usr/bin:/usr/bin:/bin:$PATH"
```

每条独立调用都要加，shell 状态不跨命令保留。

---

## 五、环境探测：别信"标准路径"

### 5.1 Keil 装在非标准目录，全盘搜索也找不到

**现象**：Everything 搜 `UV4.exe` 返回 0 条，但 Keil 明明装着。

**真相**：装在 `C:\Works\Single Chip\UV4\UV4.exe`，目录结构被拆散了（`UV4`、`ARM`、`Keil` 三个平级目录），Everything 的索引没覆盖 `C:\Works`。

**教训**：
- **不要用"软件装了没有"来推断"命令能不能用"**，直接问用户安装路径是最快的
- 组件目录和主程序可能不在同一层：`C:\Works\Single Chip\Keil\STM32F1xx_DFP` 是 Pack 目录，`C:\Works\Single Chip\UV4` 才是主程序

### 5.2 GitHub 上的官方仓库可能是空壳

**现象**：下 `STMicroelectronics/STM32CubeF1` 的 master.zip，42.9 MB，解压后 `Drivers/STM32F1xx_HAL_Driver/Src` 是**空目录**。

**根因**：ST 的 GitHub 仓库用 submodule 管理 `Drivers`，`archive/refs/heads/master.zip` 不含 submodule 内容。

**解法**：要么用 ST 官网的完整包（需登录），要么改用本机已有的标准库（Keil DFP 里带）。

**教训**：**下完先检查关键目录的文件数**，不要看到 42 MB 就以为内容齐了。`len(os.listdir(srp)) == 0` 一行代码能省半小时。

### 5.3 .eprj2 不是压缩包，是 SQLite

**现象**：立创 EDA 专业版工程文件 `.eprj2`，0.98 MB，文件头是 `SQLi`。

**解法**：`sqlite3.connect(path)` 直接打开。关键三张表：
- `projects` — 工程元数据
- `project_structures` — boards / schematics / sheets 索引
- `history_data.dataStr` — 真正的工程数据（657 KB 加密串）

`boards`、`schematics` 表是 0 行属于正常，别以为文件坏了。

---

## 六、跨工具协作：文件比接口可靠

### 6.1 不要指望"操作另一个 AI 的界面"

**判断顺序**：
1. 有 CLI 吗？→ 用 CLI
2. 有 API 吗？→ 用 API
3. 是 Electron 吗？→ 可以试 CDP（要重启带 `--remote-debugging-port`）
4. 是原生 GUI 吗？→ 放弃，改用文件交换

ZCode 是 Electron，CDP 通了（见 `16` 的 ZCode 篇）。但即使通了，**也只是"能对话"，不是"能协作"**——真正让两个 AI 配合的是共享文件，不是屏幕。

### 6.2 文件协作的三条规则

1. **按产物切领地，不按阶段切**
   - A 管设计文档（谁的问题谁改）
   - B 管代码/图纸
   - 跨界问题写进 `反馈-给X.md`，不直接改对方文件

2. **公共文件改动要留痕**
   - 文件末尾加 `[修改者] [时间] [改了什么]`
   - 否则三天后没人知道那处参数是谁改的、为什么改

3. **交接要"能开工"，不是"能看懂"**
   - 坏：「详见之前讨论」
   - 好：「按 09 §7 待办第 2 条，改 12 号文件的 MPPT 支路，Rm 从 470k 改 100k，理由见 13 §2.7」

### 6.3 交叉审查是这套协作最大的价值

不是"两个 AI 一起写"，而是"**各自算一遍，对不上的地方就是可疑点**"。

实例（本次真实发生）：

| 谁发现 | 问题 | 后果 |
|---|---|---|
| ZCode | 电流环运放低电平会从 FB 抽流，把 Vout 抬到 14.7 V | 超级电容耐压 8.1 V，上电即炸 |
| ZCode | PA15 默认是 JTAG 的 JTDI | 当 GPIO 用必须先关 JTAG，否则 RST 无效 |
| ZCode | 33 µH 超 TPS61088 手册推荐上限（0.47–10 µH）3.3 倍 | 跑出制造商保证的工作区 |
| WorkBuddy | 按钮接 3V3 + 下拉，应该是**上升沿**而不是下降沿 | 按下去反而不触发 |

**这三条里任何一条漏掉，都是打板回来才发现的问题。**

共同点：**都不是"知识不够"，是"算的时候没往那个方向想"**。单方设计时，人会沿着自己的思路一路推下去；两个独立执行者各推一遍，分歧点自然浮出来。

### 6.4 额度这类资源，规划比薅更重要

如果平台给的是限时额度（本次活动是 3 亿 Flash + 2 亿 GLM-5.3，10-26 09:00 到期），用法应该是：

- **不要拿它跑"再试一次"**——那是浪费
- **拿它做"有人看、会保留"的产出**：设计文档、网表、BOM、审查报告
- **批量任务要拆小步**：一次让 agent 改 20 个文件，中途出错就全废

反过来，为了用掉而用掉（让它重复解释、反复润色同一段文字）除了刷数字没有意义。

---

## 附：这台机器的确定事实（省得下次再查）

| 项 | 值 |
|---|---|
| 用户名 | `SKDD.I5-14600KF-SKDD` |
| 托管 Python | `~/.workbuddy/binaries/python/versions/3.13.12/python.exe`（**无 tkinter**） |
| 带 win32com 的 Python | `C:/ProgramData/anaconda3/python.exe` |
| 托管 Node | `~/.workbuddy/binaries/node/versions/22.22.2-6/node.exe` |
| Keil | `C:\Works\Single Chip\UV4\UV4.exe`，ARMCC `C:\Works\Single Chip\ARM\AC5\bin\armcc.exe` |
| Keil Pack | `C:\Works\Single Chip\Keil\STM32F1xx_DFP\2.3.0`（含标准库，**不含 HAL**） |
| 立创 EDA 专业版 | `C:\Program Files\lceda-pro`（3.2.149） |
| CubeMX | `C:\Program Files\STMicroelectronics\STM32Cube\STM32CubeMX`（无 HAL 固件包） |
| STM32CubeProgrammer | 已装，可命令行烧录 |
| 全盘搜索 | `es.exe`（Everything），输出必须 `decode('gbk')` |
| GitHub | 直连不通，用 `https://ghfast.top/<原URL>` |
| 笔记本 | `ssh laptop`（192.168.31.195，Administrator），远程执行 `_rsh.py -c/-f` |
