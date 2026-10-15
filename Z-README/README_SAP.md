
# SAP AutoTest

基于 Python 3.14、pywin32 和 SAP GUI Scripting 的 SAP 自动化工具。当前包含 SAP 登录、轮询式多 Session 原生 VBS 录制，以及后续回放和控件树提取的扩展边界。

## 用途说明

SAP AutoTest 面向需要重复操作 SAP 的业务、测试和开发人员，用于记录业务操作、整理操作步骤，并逐步形成可复用的自动化任务。它适用于交易码操作记录、回归测试准备、业务流程梳理和自动化脚本开发。

## 能提供的帮助

- 自动完成 SAP 登录，减少重复输入连接与账号信息的工作。
- 记录用户在 SAP 中的操作过程，便于复盘、分享和整理标准操作流程。
- 支持同时记录多个窗口中的操作，避免遗漏并行处理的业务步骤。
- 汇总操作中填写和选择的信息，为测试用例设计、数据准备和参数化提供参考。
- 帮助定位页面字段和控件，降低编写自动化脚本时查找元素的成本。
- 为重复性业务操作、回归验证和日常测试提供可复用的自动化基础。

## 功能边界

1. 自动化登录：读取 `utils/config_logon.json` 中的服务器与用户配置，启动 SAP Logon 并取得 SAP GUI Scripting 对象。
2. 多 Session 录制：为每个发现的 SAP Session 独立启动原生 `RecordFile` / `Record` 录制，分别产出 VBS 文件。
3. 录制产物：输出会话生命周期时间线、清单和从 VBS 提取的输入字段列表。
4. 回放准备：`Template/COM` 用于承载基于 `run(session)` 约定的 COM 自动化命令；回放引擎可基于录制产物继续扩展。
5. 控件树提取：`Archive/screen_read.vbs` 和 `utils/_getproperties.py` 是控件属性采集的既有扩展入口。

## 架构

```mermaid
flowchart TD
		Entry[Main/record.py] --> Logon[utils/_logon.py\nSapLogon]
		Logon --> Controller[RecorderController]
		Controller --> Scanner[SapRuntimeScanner]
		Scanner --> Registry[SessionRegistry]
		Registry --> Recorder1[SessionRecorder]
		Registry --> RecorderN[SessionRecorder]
		Controller --> Pipeline[RecordingPipeline]
		Recorder1 --> Pipeline
		RecorderN --> Pipeline
		Pipeline --> Artifacts[manifest.json\ntimeline.jsonl\ninputs.csv\nsessions/*.vbs]
```

录制器不使用 `WithEvents()`、COM Event Sink 或 SAP GUI Event Interface。`SapRuntimeScanner` 定时读取 `GuiApplication.Children` 和 `GuiConnection.Children`，以相邻快照的差异识别 Connection 与 Session 的创建、关闭和运行时新增。

## 模块职责

| 模块 | 职责 |
| --- | --- |
| `Main/record.py` | 加载录制配置、请求任务名、登录初始服务器、创建并运行录制控制器。 |
| `utils/_logon.py` | 启动或连接 SAP Logon，打开配置服务器并填写登录凭据。 |
| `utils/recording/controller.py` | 编排扫描、注册、录制启停、活动 Session 变更和最终产物写入。 |
| `utils/recording/scanner.py` | 轮询 SAP GUI Runtime，计算 Connection/Session 快照差异。 |
| `utils/recording/registry.py` | 维护当前受管 Session，并分配录制器内部唯一身份。 |
| `utils/recording/recorder.py` | 管理单个 Session 的 `RecordFile` 与 `Record` 属性。 |
| `utils/recording/pipeline.py` | 写入 timeline、manifest、inputs，并解析 VBS 中的字段赋值。 |
| `utils/recording/models.py` | 录制领域模型、快照模型和生命周期状态。 |

## Session 生命周期

```mermaid
stateDiagram-v2
		[*] --> DISCOVERED: scanner detects session
		DISCOVERED --> STARTING
		STARTING --> RECORDING: RecordFile and Record enabled
		STARTING --> FAILED: SAP GUI operation failed
		RECORDING --> STOPPING: scanner no longer sees session
		STOPPING --> CLOSED: Record disabled
		STOPPING --> FAILED: SAP GUI operation failed
		FAILED --> CLOSED: final cleanup
```

Session 的 SAP Runtime ID 只用于单次相邻快照比对，不能作为永久身份。`SessionRegistry` 为每次发现分配新的 `record_id`，例如 `SAPREC0001.VBS`、`SAPREC0002.VBS`；因此 SAP 重用 Session ID 时仍会产生独立的 VBS 与完整生命周期记录。

录制在至少发现过一个 Connection 后，当前 SAP GUI 中的全部 Connection 都自然关闭时结束。运行过程中新增的 Connection 和 Session 会在下一次扫描时自动纳管。没有显式的用户暂停机制。

## 目录结构

```text
SAP AutoTest/
├─ Main/
│  ├─ record.py                 # 录制入口
│  ├─ run.py                    # COM 任务执行入口
│  └─ test_recording.py         # 无 SAP 依赖单元测试
├─ utils/
│  ├─ _logon.py                 # SAP 登录
│  ├─ config_logon.json          # 登录配置
│  ├─ config_record.json         # 录制配置
│  └─ recording/                # 多 Session 录制组件
├─ Template/COM/                 # COM 自动化任务模板
├─ Archive/                      # 历史 VBS 和对象树工具
└─ recordings/                   # 运行时生成，不应手工维护
```

## 录制配置与运行

编辑 `utils/config_record.json`：

```json
{
	"server_name": "ECC QAS",
	"record_directory": "recordings",
	"poll_interval_seconds": 1.0
}
```

`record_directory` 的相对路径按项目根目录解析。`poll_interval_seconds` 必须大于 0；较小的值能更快发现运行时新增或关闭的 Session，但会增加 COM 轮询频率。

运行录制器：

```powershell
py -3.14 Main/record.py
```

程序会显示任务名输入框；任务名不能包含 Windows 路径非法字符。登录成功后，初始 Session 与随后新建的 Session 都会被独立录制。

## 录制输出

```text
recordings/
└─ TaskName/
	 ├─ manifest.json
	 ├─ timeline.jsonl
	 ├─ inputs.csv
	 └─ sessions/
			├─ SAPREC0001.VBS
			└─ SAPREC0002.VBS
```

| 文件 | 内容 |
| --- | --- |
| `sessions/SAPREC*.VBS` | SAP GUI 原生录制的单 Session VBS。 |
| `timeline.jsonl` | `session_created`、`recording_started`、`active_session_changed`、`recording_stopped`、`session_closed` 等带 UTC 时间戳事件。 |
| `manifest.json` | Connection 信息、Session 序列、VBS 映射、状态、时间和失败信息。 |
| `inputs.csv` | 从 VBS 解析的 `findById(...).text`、`.key`、`.selected` 操作。字段包括 `session_id`、`transaction`、`control_id`、`control_type`、`operation`、`sequence`。 |

## 质量与限制

- 所有录制组件使用类型注解和 dataclass，SAP COM 动态对象以 `Any` 表示。
- 单元测试不依赖 SAP GUI，可运行 `py -3.14 Main/test_recording.py`。
- 轮询架构不会接收到两个扫描周期之间创建并关闭的极短生命周期 Session；可通过降低 `poll_interval_seconds` 缩小遗漏窗口。
- SAP GUI Scripting 必须在客户端及 SAP 系统侧启用，且当前 Windows 用户需具备连接目标系统的权限。
- 登录配置包含凭据，应限制 `utils/config_logon.json` 的访问权限，避免提交真实密码到版本控制系统。