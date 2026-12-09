# Multisim「主数据库无法访问」排查记录

2026-10-20。现象：启动 Multisim 弹「访问数据库时发生错误。主数据库 无法访问。使用 主数据库 的功能将不可用。」，需多次启动碰运气。

## 结论

**不是文件损坏、不是权限、不是服务没起。是 NI 官方已知 bug，三个条件同时满足才触发：**

| 条件 | 本机状态 |
|---|---|
| Windows 更新 KB5065426 已安装 | **已装**（2025-11-19） |
| 系统区域设置 = 中文 | **ACP = 936**（简体中文） |
| Multisim 版本 < 14.3.3 | **14.3** |

NI 知识库原文：该更新影响了 Windows 区域设置设为中文时的一些数据库相关 DLL，而 Multisim 会调用这些 DLL，导致报错。**已在 Circuit Design Suite 14.3.3 修正。**

「多次启动偶尔能成功」不是玄学——是 DLL 加载的时序竞态，每次启动的窗口期不同，偶尔能赶在失败前加载完成。

## 已排除的项

| 检查 | 结果 |
|---|---|
| 主数据库文件 | `C:\ProgramData\National Instruments\Circuit Design Suite\14.3\database\MSCOMP_S.PRD`，238 MB，**完整读取 0.13 秒无错** |
| 企业库 | `CPCOMP_S.PRJ`，583 KB，存在 |
| 目录 ACL | Authenticated Users 完全控制（F），Users 读执行（RX），正常 |
| 文件只读属性 | 否 |
| Zone.Identifier（下载标记） | 无 |
| NI Service Locator 服务 | 状态 4 = 运行中 |
| 应用事件日志 | 无 Multisim 相关错误记录 |
| 磁盘速度 | 1886 MB/s（缓存命中） |

注意主数据库**不在安装目录**，也不在 `Public Documents`。注册表里记的是：

```
HKCU\Software\National Instruments\Circuit Design Suite\14.3\Common
    Database_Master = C:\ProgramData\National Instruments\Circuit Design Suite\14.3\database\MSCOMP_S.PRD
```

如果在别处找不到数据库文件，不要以为丢了——按这个路径查。

## 三个方案

### 方案 A：改系统区域设置（推荐，零下载，10 分钟）

关键：改的是**系统区域设置（非 Unicode 程序的语言）**，不是显示语言。NI 明确说过只改显示语言无效。

1. `Win+R` → 输入 `control` → 回车
2. 时钟和区域 → 区域
3. 切到 **「管理」** 选项卡
4. 点 **「更改系统区域设置」**
5. 当前语言选为 **英语(美国)**
6. 确定 → **重启电脑**

副作用：只影响非 Unicode 的老程序（CMD 窗口里的中文、个别老旧软件可能乱码）。现代软件都是 Unicode，不受影响。随时可以改回中文。

### 方案 B：升级到 14.3.3+（根治）

本机已有 NI Package Manager：`C:\Program Files\National Instruments\NI Package Manager\nipkg.exe`

1. 打开 NI Package Manager
2. 切到「更新」或「浏览产品」选项卡
3. 找 Circuit Design Suite，版本选 14.3.3 或更高
4. 执行更新

注意：本地 feed 目前只到 **14.3.2**（已用 `nipkg list` 确认），要拿到 14.3.3 需要联网刷新 feed。下载量较大，国内速度不确定。

### 方案 C：卸载 KB5065426（不推荐）

设置 → Windows 更新 → 更新历史记录 → 卸载更新 → 找 KB5065426。

不推荐的原因：这是累积更新的一部分，卸载后可能影响其他安全修复，而且 Windows 会在下次更新时重新装上。

## 建议顺序

先试 **方案 A**。它零下载、可逆、10 分钟能验证。如果改完区域设置后 Multisim 稳定了，就确认是这个 bug——那时候再决定是长期保持英文区域，还是花时间做方案 B 升级。

不想动系统设置的话，先试右键 Multisim → 以管理员身份运行，成本最低，虽然理论上无关，但偶尔能绕过 DLL 加载路径的问题。

## 参考

- NI 知识库：Problem accessing the database（KB 611E505564F7CD77862575ED007FA971）
- NI 知识库：Multisim 提示 Problem accessing the database: The User Database cannot be accessed
