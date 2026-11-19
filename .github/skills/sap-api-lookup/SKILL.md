---
name: sap-api-lookup
description: "Use when looking up SAP GUI Scripting API documentation, searching for SAP GUI methods, properties, events, enumerations, or retrieving information from sap_gui_scripting_api.md. Enforces mandatory two-step indexed search (index first, line range second) and strictly prohibits full-document reading to minimize token usage."
---

# SAP GUI Scripting API 索引化检索 Skill (Indexed Document Lookup)

本 Skill 用于规范在开发和自动化测试过程中对大型 SAP GUI Scripting API 文档（`.github/skills/sap-api-lookup/assets/sap_gui_scripting_api.md`，27,530+ 行）的检索流程。

---

## 核心规则 (Core Execution Rules)

1. **绝对禁止全量读取/无索引检索 (STRICT PROHIBITION)**
   - **严禁**直接对 `.github/skills/sap-api-lookup/assets/sap_gui_scripting_api.md` 执行全文读取（如 `read_file` 不指定或指定超大行号范围）。
   - **严禁**在未查阅索引前在主 MD 文件中盲目盲搜。

2. **强制执行两步检索法 (Mandatory Two-Step Lookup Workflow)**
   - **步骤 1：查阅索引文件 (Step 1: Consult Index)**
     - 优先读取索引文件 `.github/skills/sap-api-lookup/assets/sap_gui_scripting_api_INDEX.md` 或 `.github/skills/sap-api-lookup/assets/sap_gui_scripting_api_INDEX.json`。
     - 根据要查询的对象类名（如 `GuiGridView`, `GuiSession`, `GuiTableControl`）、方法、属性、事件或错误码，找到在主文档中的**起始行号 (start_line)** 和 **结束行号 (end_line)**。
   - **步骤 2：按行号精准切片读取 (Step 2: Targeted Line Range Read)**
     - 仅对 `.github/skills/sap-api-lookup/assets/sap_gui_scripting_api.md` 指定刚才获取的 `startLine` 和 `endLine` 范围进行 `read_file` 操作。

---

## 快速索引映射 (Quick Reference Map)

| 核心模块 / 对象类名 | PDF页码 | 主文档行号范围 (Line Range) | 索引位置 / 关键字 |
| :--- | :--- | :--- | :--- |
| **文档总览与架构** | Page 5-7 | [L219-L310](assets/sap_gui_scripting_api.md#L219-L310) | Section 1.0 |
| **服务器/客户端要求** | Page 8-9 | [L311-L384](assets/sap_gui_scripting_api.md#L311-L384) | Section 1.1 |
| **全类汇总表 (Classes Table)**| Page 10-17| [L385-L1063](assets/sap_gui_scripting_api.md#L385-L1063) | Section 1.2 Summary |
| **GuiApplication** | Page 38 | [L3308-L4199](assets/sap_gui_scripting_api.md#L3308-L4199) | OpenConnection, ActiveSession, ConnectionString |
| **GuiConnection** | Page 85 | [L7157-L7337](assets/sap_gui_scripting_api.md#L7157-L7337) | Sessions, CloseSession, ConnectionString |
| **GuiSession** | Page 189 | [L16207-L17539](assets/sap_gui_scripting_api.md#L16207-L17539) | findById, SendCommand, Info, Record, StartTransaction |
| **GuiMainWindow** | Page 148 | [L12884-L13243](assets/sap_gui_scripting_api.md#L12884-L13243) | ResizeWorkingPane, GuiFocus, SystemFocus |
| **GuiModalWindow** | Page 163 | [L14046-L14300](assets/sap_gui_scripting_api.md#L14046-L14300) | PopupDialogText, IsPopupDialog |
| **GuiGridView** | Page 117 | [L9703-L11506](assets/sap_gui_scripting_api.md#L9703-L11506) | GetCellValue, ModifyCell, PressButton, ColumnCount |
| **GuiTableControl** | Page 234 | [L20186-L20613](assets/sap_gui_scripting_api.md#L20186-L20613) | Rows, Columns, GetAbsoluteRow, GetCell |
| **GuiTree** | Page 263 | [L22570-L23835](assets/sap_gui_scripting_api.md#L22570-L23835) | SelectNode, ExpandNode, GetNodeTextByKey |
| **GuiStatusbar** | Page 222 | [L19204-L19586](assets/sap_gui_scripting_api.md#L19204-L19586) | MessageType, MessageId, MessageNumber, MessageParameter |
| **GuiTextField** | Page 250 | [L21521-L21907](assets/sap_gui_scripting_api.md#L21521-L21907) | Text, CaretPosition, DisplayedText |
| **GuiButton** | Page 54 | [L4604-L4795](assets/sap_gui_scripting_api.md#L4604-L4795) | Press, Emphasized |
| **GuiComboBox** | Page 75 | [L6274-L6619](assets/sap_gui_scripting_api.md#L6274-L6619) | Key, Value, Entries |
| **事件列表 (Events)** | Page 291 | [L25177-L25666](assets/sap_gui_scripting_api.md#L25177-L25666) | Change, StartRequest, EndRequest, CreateSession |
| **枚举表 (Enumerations)** | Page 297 | [L25667-L27176](assets/sap_gui_scripting_api.md#L25667-L27176) | GuiComponentType, GuiErrorType, GuiMagicDispIDs |
| **ROT 访问 (SapGuiAuto)** | Page 317 | [L27177-L27262](assets/sap_gui_scripting_api.md#L27177-L27262) | GetScriptingEngine |
| **ROT 访问 (CSapROTWrapper)**| Page 319| [L27263-L27409](assets/sap_gui_scripting_api.md#L27263-L27409) | GetROTEntry("SAPGUI") |

---

## 示例检索步骤 (Workflow Example)

假设需要查询如何获取 `GuiGridView` 单元格的值：

1. **查索引**: 查看 [sap_gui_scripting_api_INDEX.md](assets/sap_gui_scripting_api_INDEX.md) 或 [sap_gui_scripting_api_INDEX.json](assets/sap_gui_scripting_api_INDEX.json)，找到 `GuiGridView Object` 的行号范围为 `L9703-L11506`，其中 `GetCellValue` 方法位于 `Methods` 小节（约 `L9716` 开始）。
2. **读切片**: 调用 `read_file(filePath=".github/skills/sap-api-lookup/assets/sap_gui_scripting_api.md", startLine=9716, endLine=9750)` 获取该方法的准确语法与说明。
3. **完成任务**: 不读取其它无关行，显著节省上下文 Token。
