# Project-wide Copilot Instructions

## 文档检索规范 (Document Search Instructions)

1. **绝对禁止全量读取大型 Markdown 文档**：当需要检索或查阅 `Z-README/sap_gui_scripting_api.md` 或工作区中的大型说明文档时，**禁止**无限制地全局读取整个 md 文件。
2. **强制使用索引定位 (Indexed Search)**：
   - 必须优先查阅索引文件 `Z-README/sap_gui_scripting_api_INDEX.md` 或 `Z-README/sap_gui_scripting_api_INDEX.json`。
   - 从索引文件中获取目标章节/对象/方法的起始行号 (`start_line`) 与结束行号 (`end_line`)。
   - 再使用 `read_file` 工具对原始文档进行精准按行切片读取。
3. **遵循 `sap-api-lookup` Skill 流程**：涉及 SAP GUI Scripting API 的方法、属性、事件及枚举查询时，遵循 `.github/skills/sap-api-lookup/SKILL.md` 中规定的两步检索工作流。
