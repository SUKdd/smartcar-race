# 仿真

Multisim 14.3 已装（`C:\Program Files (x86)\National Instruments\Circuit Design Suite 14.3\multisim.exe`）。

**我无法远程驱动 Multisim**：它的自动化 ProgID 是 `MultisimInterface.MultisimApp`，但 ROT 里的条目不可访问，`GetActiveObject` 和 `Dispatch` 都报 `MK_E_UNAVAILABLE`，进程起来等 80 秒也没恢复。所以下面的操作要你手动点，我把文件和对照值都备好了。

---

## 一、先纠正「放探针」

Multisim 里看波形有三种方式，探针是最差的一种：

| 方式 | 操作 | 能看什么 | 结论 |
|---|---|---|---|
| 探针 Probe | 仪器栏拖黄色小夹子到导线 | **只显示瞬时数值**，不画波形 | 快速看工作点时用 |
| 示波器 | 仪器栏拖 Oscilloscope，连线到节点 | 波形，双通道 | 看纹波直观 |
| **瞬态分析** | `Simulate → Analyses and Simulation` | **任意节点波形 + 可导出数据** | **推荐** |

**跑瞬态分析不需要放任何探针或仪器**，直接在 Output 标签里选节点就行。放探针反而多余。

探针的位置：右侧仪器工具栏（View → Toolbars → Instruments 打开），Voltage Probe / Current Probe 两个图标，拖到节点上。

---

## 二、导入网表（30 秒）

文件：`仿真/boost_TPS61088.cir`

1. Multisim 菜单 `File → Open`
2. 右下角文件类型下拉，选 **SPICE Netlist (\*.cir; \*.net)**
3. 选中 `boost_TPS61088.cir`，打开
4. 弹出 SPICE Netlist Import 对话框，直接点 **OK**（默认设置即可）
5. 原理图会自动生成并摆好

生成的图会比较丑（自动布局），元件位置可能交叠，**先按 Ctrl+A 再点一下空白处**重排，或者直接不管——不影响仿真。

## 三、跑瞬态分析

1. `Simulate → Analyses and Simulation`（快捷键可能是 Ctrl+M）
2. 左侧选 **Transient Analysis**
3. 参数按下面填：

| 项 | 值 |
|---|---|
| Start time | 0 |
| End time | 500 µ |
| **Initial conditions** | **User-defined** |
| Maximum time step | 5 n |
| 自动生成时间步长 | 不勾 |

4. 切到 **Output** 标签页：
   - 在变量列表里选 `V(out)` → Add
   - 选 `I(L1)` → Add
   - 再选 `V(sw)` → Add（看开关节点）
5. 点 **Run**

网表里已经写了 `.tran 5n 500u 400u`，Multisim 会自己带上；如果对话框里的值和上面不一致，以对话框为准手动改。

## 四、对照值（我算的，跑完对一下）

如果仿真正确，你应该看到：

| 量 | 期望值 | 判据 |
|---|---|---|
| V(out) 稳态 | **7.94 V** ± 0.05 | 低于 7.8 说明占空比或模型有问题 |
| V(out) 峰峰纹波 | **3.5 mV** | 数量级对就行，±50% 内可接受 |
| I(L1) 平均 | **0.364 A** | |
| I(L1) 峰峰 | **0.102 A** | 差了说明 L 值没进去 |
| V(sw) 峰峰 | 约 7.94 V | 开关节点应在 0 ~ Vout 之间跳变 |

看纹波的方法：波形窗口里放大到最后 2 µs（一个开关周期），量峰峰值。**不要看整个 100 µs 的峰峰**，那里面混了 LC 谐振的残余，会大好几倍（我第一次就栽在这）。

---

## 五、如果导入失败

网表导入偶尔会因为模型语法不被识别而失败，退路是手搭。元件位置：

| 元件 | Multisim 库路径 | 参数 |
|---|---|---|
| 直流源 V1 | Sources → POWER_SOURCES → DC_POWER | 5.5 V |
| 脉冲源 Vpwm | Sources → SIGNAL_VOLTAGE_SOURCES → PULSE_VOLTAGE | V1=0 V2=5, 延迟 0, 上升 1n, 下降 1n, 脉宽 614.6n, 周期 2u |
| 电感 L1 | Basic → INDUCTOR | 33 µH |
| 电容 C1 | Basic → CAPACITOR | 44 µF |
| 电阻 R1 | Basic → RESISTOR | 31.5 Ω |
| MOS 开关 | Transistors → MOSFET → N 沟道增强型 | 栅极接 Vpwm |
| 二极管 D1 | Diodes → DIODE | |

接法：

```
V1 正极 → L1 → sw 节点
sw 节点 → MOS 漏极，MOS 源极 → GND，MOS 栅极 → Vpwm
sw 节点 → D1 阳极，D1 阴极 → out 节点
out 节点 → C1 → GND
out 节点 → R1 → GND
```

Boost 的二极管方向是**阳极接开关节点、阴极接输出**，接反了不升压。

---

## 六、为什么还留了 Python 仿真

`../_sim_boost.py` 是同一套方程用 numpy 积分的版本，零依赖、改参数方便、能一次跑完所有工况。已经用它验证过：

| 项 | 数值仿真 | 解析 |
|---|---|---|
| Vout | 7.939 V | 7.94 V |
| 单周期纹波 | 3.50 mV | 3.52 mV |
| I(L1) 纹波 | 0.102 A | 0.102 A |
| 效率 | 96.8% | 报告 95.8% |

Multisim 的价值在**非线性与寄生**：MOS 开关瞬态、二极管反向恢复、电感饱和。这些 numpy 模型没有。所以两个都留着，粗调参数用脚本，精校用 Multisim。
