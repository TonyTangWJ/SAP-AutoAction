# SAP-AutoAction

中文 | [English](README.en.md)

## 中文

SAP-AutoAction 是一个基于 SAP GUI Scripting 的 Windows 自动化工具。它可以录制 SAP GUI 操作并生成可编辑的任务数据，然后按 CSV 中配置的任务和输入组批量回放操作。回放时，工具会按需登录 SAP、复用会话，并记录执行日志和 SAP 状态栏信息。

### 功能

- **录制操作**：动态发现 SAP GUI 会话并记录 GUI 操作，生成 `timeline.jsonl` 和 `inputs.csv`。
- **批量回放**：读取任务表，按 `GP` 输入组替换录制时的文本值，并执行操作时间线。
- **错误和状态记录**：为任务生成日志；可在配置中设置属性/值替换规则及 SAP 状态消息处理。
- **SAP API 文档检索 Skill**：`.github/skills/sap-api-lookup/` 为 Copilot 提供 SAP GUI Scripting API 检索能力。它先查阅本地索引，再按索引行号读取 API 文档中的相关片段，帮助查找对象、方法、属性、事件和枚举，并避免读取整份大型文档。

### 环境要求

- Windows
- Python 3.10 或更高版本
- 已安装 SAP GUI for Windows，且客户端和 SAP 系统均允许 SAP GUI Scripting
- `requirements.txt` 中列出的 Python 依赖
- 可用的 SAP 系统连接，以及经授权的 SAP 凭据

### 启用 SAP GUI Scripting

1. **在 SAP GUI 客户端启用**：先登录 SAP 打开 SAP GUI 窗口，按 `Alt+F12`，选择 **Options** → **Accessibility & Scripting** → **Scripting**，勾选 **Enable scripting**。不同 SAP GUI 版本或语言的菜单名称可能略有不同。
2. **确认 SAP 系统端允许**：Scripting 还可能受 SAP 系统配置限制，例如 `sapgui/user_scripting`、`sapgui/user_scripting_per_user` 或只读设置。若客户端选项不可用或连接后仍提示禁用，请联系 SAP Basis 管理员检查系统策略；不要自行修改生产系统参数。
3. **重新连接并验证**：保存客户端选项后重新连接 SAP，再运行录制或回放命令。

### 配置

运行前检查 `utils/config_SYS.json`、`utils/config_record.json` 和 `utils/config_run.json`：

- `config_SYS.json`：SAP 连接名称、客户端、语言和登录凭据。连接名称必须与 SAP Logon 中的名称一致。
- `config_record.json`：录制使用的 `server_name` 和录制输出目录。
- `config_run.json`：批量回放的任务路径、输入替换、会话等待和 SAP 状态消息处理参数，详见下文。

请勿将真实密码提交到版本控制。提交或分享项目之前，应清除配置文件中的真实凭据；优先使用本地受保护的配置文件，并确保其不会被提交。仅在你有权限的 SAP 系统和数据上运行。

配置中的相对路径按项目根目录解析。当前默认任务表为 `Template/RUN/Task_Run.csv`，录制输出目录为 `Recordings`。

#### `config_run.json` 参数说明

| 参数 | 功能 |
| --- | --- |
| `task_table_path` | 批量任务 CSV 的路径。任务按 CSV 行顺序执行；每行的 `task_name` 和 `parent_file_path` 决定对应录制目录。 |
| `log_directory` | 日志根目录。运行器在此目录下生成主日志、任务/输入组明细日志和错误日志。 |
| `result_path` | 结果目录路径，目前会被读取和解析，但当前运行器没有使用它写入结果文件；修改此值不会改变现有日志或录制文件的输出位置。 |
| `input_placeholder` | 时间线中用于表示动态业务编号的精确占位符。若回放遇到该值，会使用当前输入组此前从 SAP 状态栏捕获的编号；未捕获到编号时会报错。 |
| `property_replacements` | 将录制时间线中的属性/方法名映射为回放时调用的名称。例如 `selectContextMenuItem` 可映射到 `selectContextMenuItemByText`。 |
| `value_replacements` | 按正则表达式匹配时间线中的字符串值并替换为指定文本。按配置顺序检查，命中首条规则后停止；匹配的值会整体替换。 |
| `session_ready_timeout_seconds` | 等待 SAP 会话就绪或退出忙碌状态的最长秒数。必须是大于 0 的数字。 |
| `status_message_types` | 需要写入主日志的 SAP 状态栏消息类型列表（但 `error_message_types` 中的类型优先写入错误日志）。常见类型包括 `S`（成功）、`W`（警告）、`E`（错误）、`I`（信息）和 `A`（中止）。 |
| `error_message_types` | 需要写入错误日志的状态消息类型列表；必须是 `status_message_types` 的子集。 |
| `status_number_patterns` | 按 `task_name` 配置的正则表达式，用于从状态栏参数或消息文本中提取业务编号。若正则含名为 `number` 的捕获组，则使用该组；否则使用整个匹配结果。提取的编号可供 `input_placeholder` 回放替换。 |

例如，`status_number_patterns` 中为 `ME21N` 配置 `(?<!\\d)(?P<number>\\d{10})(?!\\d)`，表示在该任务的状态栏消息中提取独立的 10 位数字。JSON 字符串中的反斜杠需要写成双反斜杠。

### 使用方法

在项目根目录打开 PowerShell，先安装依赖：

```powershell
python -m pip install -r requirements.txt
```

**录制一个任务**

```powershell
python -m Main.record
```

按提示输入任务名称，然后在 SAP GUI 中完成需要录制的操作。录制器会跟踪发现的 SAP 会话；完成后关闭相关连接以结束录制。任务目录中会生成：

- `timeline.jsonl`：会话生命周期和 SAP GUI 操作时间线。
- `inputs.csv`：从录制文本操作提取的输入值，可用于参数化回放。

例如，任务 `T0001` 的文件位于 `Recordings/T0001/`。

**配置并运行批量任务**

编辑 `Template/RUN/Task_Run.csv`，按 CSV 表头添加任务。每行的 `task_name` 指向录制任务目录名，`parent_file_path` 指向其父目录；例如 `T0001,Recordings` 对应 `Recordings/T0001/`。

检查该任务目录下的 `inputs.csv`。每行包含 `GP`（输入组）、`connection`、`control_id` 和 `text`。为每个 `GP` 提供与时间线中文本输入事件数量相匹配的值。

运行回放：

```powershell
python -m Main.run
```

回放会按照任务表顺序执行任务，并使用 `GP` 分组中的输入值。请先在非生产环境中验证录制和任务数据。

### 目录概览

```text
Main/                   录制和回放入口
utils/                  SAP 登录、配置、录制和运行辅助模块
Template/RUN/            批量运行任务表模板
Recordings/              录制任务数据
.github/skills/           Copilot 技能（包括 SAP API 检索）
```

### 常见问题

- **找不到 SAP GUI 或连接失败**：确认 SAP GUI for Windows 已安装，且配置中的连接名称与 SAP Logon 一致。
- **无法访问 SAP GUI Scripting**：确认 SAP GUI 和服务器端均允许 Scripting，并检查当前账户权限。
- **运行时找不到任务文件**：检查任务表中的 `task_name`、`parent_file_path` 和配置文件中的路径。
- **输入数量不匹配**：检查 `inputs.csv` 的文本值数量是否与 `timeline.jsonl` 中的文本输入事件一致。

### 许可证

本项目采用 MIT License，详见 [LICENSE](LICENSE)。


