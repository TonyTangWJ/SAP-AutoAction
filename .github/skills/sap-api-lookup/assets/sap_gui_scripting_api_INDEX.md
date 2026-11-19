# SAP GUI Scripting API 快速检索索引 (Fast Index Directory)

本索引专为大型文档 [sap_gui_scripting_api.md](Z-README/sap_gui_scripting_api.md) (共 27,530 行) 建立。在后续代码编写、问题排查或 AI 辅助开发中，**优先查阅本索引文件**，通过行号或章节精准读取所需 API 详情，可**节省 95%+ 的 Token 消耗**。

---

## 目录导航 (Table of Contents)

1. [文档整体结构 (Document Overview)](#1-文档整体结构-document-overview)
2. [核心与常用对象 (Core & Frequently Used Objects)](#2-核心与常用对象-core--frequently-used-objects)
3. [全部 API 对象全明细 (All 75 Objects Reference)](#3-全部-api-对象全明细-all-75-objects-reference)
4. [事件与回调 (Events Index - Section 1.3)](#4-事件与回调-events-index---section-13)
5. [枚举与常量表 (Enumerations Index - Section 1.4)](#5-枚举与常量表-enumerations-index---section-14)
6. [ROT 访问辅助接口 (ROT Helpers - Sections 2 & 3)](#6-rot-访问辅助接口-rot-helpers---sections-2--3)

---

## 1. 文档整体结构 (Document Overview)

| 章节编号 | 章节名称 / 核心主题 | PDF页码 | 行号范围 (Line Range) |
| :--- | :--- | :--- | :--- |
| 概述 | 简介、用途 (Purpose)、集成与特性 (Features) | Page 5-7 | [sap_gui_scripting_api.md#L219-L310](Z-README/sap_gui_scripting_api.md#L219-L310) |
| 1.1 | Requirements and Remarks (服务器/客户端要求与Note) | Page 8-9 | [sap_gui_scripting_api.md#L311-L384](Z-README/sap_gui_scripting_api.md#L311-L384) |
| 1.2 汇总 | Classes Summary (所有75个对象类简表) | Page 10-17 | [sap_gui_scripting_api.md#L385-L1063](Z-README/sap_gui_scripting_api.md#L385-L1063) |
| 1.2.x | Objects Detailed Specification (所有对象的详细说明) | Page 17-290 | [sap_gui_scripting_api.md#L1064-L25176](Z-README/sap_gui_scripting_api.md#L1064-L25176) |
| 1.2.3.1 | Connection Strings (连接字符串、Router与消息服务器语法) | Page 45-48 | [sap_gui_scripting_api.md#L3978-L4199](Z-README/sap_gui_scripting_api.md#L3978-L4199) |
| 1.3 | Events (全局与会话事件列表及 Change 事件详解) | Page 291-296 | [sap_gui_scripting_api.md#L25177-L25666](Z-README/sap_gui_scripting_api.md#L25177-L25666) |
| 1.4 | Enumerations (类型、错误码、DispID、弹窗枚举) | Page 297-316 | [sap_gui_scripting_api.md#L25667-L27176](Z-README/sap_gui_scripting_api.md#L25667-L27176) |
| 2 | ROT Entry Helper (SapGuiAuto 对象) | Page 317-318 | [sap_gui_scripting_api.md#L27177-L27262](Z-README/sap_gui_scripting_api.md#L27177-L27262) |
| 3 | ROT Access Helper (CSapROTWrapper 对象 - AutoIt/JAWS等) | Page 319-321 | [sap_gui_scripting_api.md#L27263-L27409](Z-README/sap_gui_scripting_api.md#L27263-L27409) |

---

## 2. 核心与常用对象 (Core & Frequently Used Objects)

### [1.2.3 GuiApplication Object](Z-README/sap_gui_scripting_api.md#L3308-L4199)
- **PDF页码**: Page 38 | **行号范围**: [L3308-L4199](Z-README/sap_gui_scripting_api.md#L3308-L4199)
- **简述**: 
- **快速子项跳转**: [Description](Z-README/sap_gui_scripting_api.md#L3310) | [Remarks](Z-README/sap_gui_scripting_api.md#L3323) | [Example](Z-README/sap_gui_scripting_api.md#L3333) | [Methods](Z-README/sap_gui_scripting_api.md#L3379) | [Properties](Z-README/sap_gui_scripting_api.md#L3610) | [Events](Z-README/sap_gui_scripting_api.md#L3830) | [Connection Strings](Z-README/sap_gui_scripting_api.md#L3984) | [Simple Connection Strings](Z-README/sap_gui_scripting_api.md#L3995) | [SAP Routers](Z-README/sap_gui_scripting_api.md#L4049) | [Message Servers and Logon Groups](Z-README/sap_gui_scripting_api.md#L4094) | [Symbolic System Names](Z-README/sap_gui_scripting_api.md#L4145) | [Formal Syntax](Z-README/sap_gui_scripting_api.md#L4173)

### [1.2.6 GuiButton Object](Z-README/sap_gui_scripting_api.md#L4604-L4795)
- **PDF页码**: Page 54 | **行号范围**: [L4604-L4795](Z-README/sap_gui_scripting_api.md#L4604-L4795)
- **简述**: SAP GUI Scripting API 54 PUBLIC
- **快速子项跳转**: [Description](Z-README/sap_gui_scripting_api.md#L4609) | [Methods](Z-README/sap_gui_scripting_api.md#L4619) | [Properties](Z-README/sap_gui_scripting_api.md#L4655)

### [1.2.12 GuiComboBox Object](Z-README/sap_gui_scripting_api.md#L6274-L6619)
- **PDF页码**: Page 75 | **行号范围**: [L6274-L6619](Z-README/sap_gui_scripting_api.md#L6274-L6619)
- **简述**: 
- **快速子项跳转**: [Description](Z-README/sap_gui_scripting_api.md#L6276) | [Methods](Z-README/sap_gui_scripting_api.md#L6290) | [Properties](Z-README/sap_gui_scripting_api.md#L6322)

### [1.2.17 GuiConnection Object](Z-README/sap_gui_scripting_api.md#L7157-L7337)
- **PDF页码**: Page 85 | **行号范围**: [L7157-L7337](Z-README/sap_gui_scripting_api.md#L7157-L7337)
- **简述**: 
- **快速子项跳转**: [Description](Z-README/sap_gui_scripting_api.md#L7159) | [Remarks](Z-README/sap_gui_scripting_api.md#L7169) | [Methods](Z-README/sap_gui_scripting_api.md#L7183) | [Properties](Z-README/sap_gui_scripting_api.md#L7224)

### [1.2.30 GuiGridView Object](Z-README/sap_gui_scripting_api.md#L9703-L11506)
- **PDF页码**: Page 117 | **行号范围**: [L9703-L11506](Z-README/sap_gui_scripting_api.md#L9703-L11506)
- **简述**: 
- **快速子项跳转**: [Description](Z-README/sap_gui_scripting_api.md#L9705) | [Example](Z-README/sap_gui_scripting_api.md#L9711) | [Methods](Z-README/sap_gui_scripting_api.md#L9716) | [Properties](Z-README/sap_gui_scripting_api.md#L11183)

### [1.2.34 GuiMainWindow Object](Z-README/sap_gui_scripting_api.md#L12884-L13243)
- **PDF页码**: Page 148 | **行号范围**: [L12884-L13243](Z-README/sap_gui_scripting_api.md#L12884-L13243)
- **简述**: 
- **快速子项跳转**: [Description](Z-README/sap_gui_scripting_api.md#L12886) | [Methods](Z-README/sap_gui_scripting_api.md#L12895) | [Table GUI_FKEY](Z-README/sap_gui_scripting_api.md#L13048) | [Properties](Z-README/sap_gui_scripting_api.md#L13052)

### [1.2.39 GuiModalWindow Object](Z-README/sap_gui_scripting_api.md#L14046-L14300)
- **PDF页码**: Page 163 | **行号范围**: [L14046-L14300](Z-README/sap_gui_scripting_api.md#L14046-L14300)
- **简述**: 
- **快速子项跳转**: [Description](Z-README/sap_gui_scripting_api.md#L14048) | [Methods](Z-README/sap_gui_scripting_api.md#L14054) | [Properties](Z-README/sap_gui_scripting_api.md#L14141)

### [1.2.49 GuiSession Object](Z-README/sap_gui_scripting_api.md#L16207-L17539)
- **PDF页码**: Page 189 | **行号范围**: [L16207-L17539](Z-README/sap_gui_scripting_api.md#L16207-L17539)
- **简述**: 
- **快速子项跳转**: [Description](Z-README/sap_gui_scripting_api.md#L16209) | [Remarks](Z-README/sap_gui_scripting_api.md#L16219) | [Methods](Z-README/sap_gui_scripting_api.md#L16235) | [Properties](Z-README/sap_gui_scripting_api.md#L16668) | [Events](Z-README/sap_gui_scripting_api.md#L17084)

### [1.2.56 GuiStatusbar Object](Z-README/sap_gui_scripting_api.md#L19204-L19586)
- **PDF页码**: Page 222 | **行号范围**: [L19204-L19586](Z-README/sap_gui_scripting_api.md#L19204-L19586)
- **简述**: 
- **快速子项跳转**: [Description](Z-README/sap_gui_scripting_api.md#L19206) | [Methods](Z-README/sap_gui_scripting_api.md#L19216) | [Properties](Z-README/sap_gui_scripting_api.md#L19310)

### [1.2.61 GuiTableControl Object](Z-README/sap_gui_scripting_api.md#L20186-L20613)
- **PDF页码**: Page 234 | **行号范围**: [L20186-L20613](Z-README/sap_gui_scripting_api.md#L20186-L20613)
- **简述**: 
- **快速子项跳转**: [Description](Z-README/sap_gui_scripting_api.md#L20188) | [Methods](Z-README/sap_gui_scripting_api.md#L20199) | [Properties](Z-README/sap_gui_scripting_api.md#L20349)

### [1.2.65 GuiTextField](Z-README/sap_gui_scripting_api.md#L21521-L21907)
- **PDF页码**: Page 250 | **行号范围**: [L21521-L21907](Z-README/sap_gui_scripting_api.md#L21521-L21907)
- **简述**: 
- **快速子项跳转**: [Description](Z-README/sap_gui_scripting_api.md#L21523) | [Methods](Z-README/sap_gui_scripting_api.md#L21529) | [Properties](Z-README/sap_gui_scripting_api.md#L21607)

### [1.2.69 GuiTree Object](Z-README/sap_gui_scripting_api.md#L22570-L23835)
- **PDF页码**: Page 263 | **行号范围**: [L22570-L23835](Z-README/sap_gui_scripting_api.md#L22570-L23835)
- **简述**: 
- **快速子项跳转**: [Example](Z-README/sap_gui_scripting_api.md#L22572) | [Methods](Z-README/sap_gui_scripting_api.md#L22594) | [Properties](Z-README/sap_gui_scripting_api.md#L23641)

---

## 3. 全部 API 对象全明细 (All 75 Objects Reference)

| 章节号 | 对象类名 (Object Name) | PDF页码 | 行号定位 (Line Range) | 包含子项导航 (Sections) |
| :--- | :--- | :--- | :--- | :--- |
| 1.2.1 | [GuiAbapEditor Object](Z-README/sap_gui_scripting_api.md#L1064-L2688) | Page 17 | [L1064-L2688](Z-README/sap_gui_scripting_api.md#L1064-L2688) | [Methods](Z-README/sap_gui_scripting_api.md#L1070), [Properties](Z-README/sap_gui_scripting_api.md#L2578) |
| 1.2.2 | [GuiApoGrid Object](Z-README/sap_gui_scripting_api.md#L2689-L3307) | Page 31 | [L2689-L3307](Z-README/sap_gui_scripting_api.md#L2689-L3307) | [Remarks](Z-README/sap_gui_scripting_api.md#L2695), [Example](Z-README/sap_gui_scripting_api.md#L2707), [Methods](Z-README/sap_gui_scripting_api.md#L2712), [Properties](Z-README/sap_gui_scripting_api.md#L3038) |
| 1.2.3 | [GuiApplication Object](Z-README/sap_gui_scripting_api.md#L3308-L4199) | Page 38 | [L3308-L4199](Z-README/sap_gui_scripting_api.md#L3308-L4199) | [Description](Z-README/sap_gui_scripting_api.md#L3310), [Remarks](Z-README/sap_gui_scripting_api.md#L3323), [Example](Z-README/sap_gui_scripting_api.md#L3333), [Methods](Z-README/sap_gui_scripting_api.md#L3379), [Properties](Z-README/sap_gui_scripting_api.md#L3610), [Events](Z-README/sap_gui_scripting_api.md#L3830), [Connection Strings](Z-README/sap_gui_scripting_api.md#L3984), [Simple Connection Strings](Z-README/sap_gui_scripting_api.md#L3995), [SAP Routers](Z-README/sap_gui_scripting_api.md#L4049), [Message Servers and Logon Groups](Z-README/sap_gui_scripting_api.md#L4094), [Symbolic System Names](Z-README/sap_gui_scripting_api.md#L4145), [Formal Syntax](Z-README/sap_gui_scripting_api.md#L4173) |
| 1.2.4 | [GuiBarChart Object](Z-README/sap_gui_scripting_api.md#L4200-L4461) | Page 48 | [L4200-L4461](Z-README/sap_gui_scripting_api.md#L4200-L4461) | [Description](Z-README/sap_gui_scripting_api.md#L4205), [Example](Z-README/sap_gui_scripting_api.md#L4213), [Methods](Z-README/sap_gui_scripting_api.md#L4215), [Properties](Z-README/sap_gui_scripting_api.md#L4340) |
| 1.2.5 | [GuiBox Object](Z-README/sap_gui_scripting_api.md#L4462-L4603) | Page 53 | [L4462-L4603](Z-README/sap_gui_scripting_api.md#L4462-L4603) | [Description](Z-README/sap_gui_scripting_api.md#L4464), [Methods](Z-README/sap_gui_scripting_api.md#L4472), [Properties](Z-README/sap_gui_scripting_api.md#L4491) |
| 1.2.6 | [GuiButton Object](Z-README/sap_gui_scripting_api.md#L4604-L4795) | Page 54 | [L4604-L4795](Z-README/sap_gui_scripting_api.md#L4604-L4795) | [Description](Z-README/sap_gui_scripting_api.md#L4609), [Methods](Z-README/sap_gui_scripting_api.md#L4619), [Properties](Z-README/sap_gui_scripting_api.md#L4655) |
| 1.2.7 | [GuiCalendar Object](Z-README/sap_gui_scripting_api.md#L4796-L5363) | Page 57 | [L4796-L5363](Z-README/sap_gui_scripting_api.md#L4796-L5363) | [Description](Z-README/sap_gui_scripting_api.md#L4798), [Example](Z-README/sap_gui_scripting_api.md#L4804), [Methods](Z-README/sap_gui_scripting_api.md#L4809), [Properties](Z-README/sap_gui_scripting_api.md#L5124) |
| 1.2.8 | [GuiChart Object](Z-README/sap_gui_scripting_api.md#L5364-L5622) | Page 63 | [L5364-L5622](Z-README/sap_gui_scripting_api.md#L5364-L5622) | [Description](Z-README/sap_gui_scripting_api.md#L5366), [Example](Z-README/sap_gui_scripting_api.md#L5375), [Methods](Z-README/sap_gui_scripting_api.md#L5377), [Properties](Z-README/sap_gui_scripting_api.md#L5512) |
| 1.2.9 | [GuiCheckBox Object](Z-README/sap_gui_scripting_api.md#L5623-L5934) | Page 67 | [L5623-L5934](Z-README/sap_gui_scripting_api.md#L5623-L5934) | [Description](Z-README/sap_gui_scripting_api.md#L5625), [Methods](Z-README/sap_gui_scripting_api.md#L5631), [Properties](Z-README/sap_gui_scripting_api.md#L5709) |
| 1.2.10 | [GuiCollection Collection](Z-README/sap_gui_scripting_api.md#L5935-L6087) | Page 70 | [L5935-L6087](Z-README/sap_gui_scripting_api.md#L5935-L6087) | [Description](Z-README/sap_gui_scripting_api.md#L5937), [Methods](Z-README/sap_gui_scripting_api.md#L5950), [Properties](Z-README/sap_gui_scripting_api.md#L6011) |
| 1.2.11 | [GuiColorSelector Object](Z-README/sap_gui_scripting_api.md#L6088-L6273) | Page 72 | [L6088-L6273](Z-README/sap_gui_scripting_api.md#L6088-L6273) | [Description](Z-README/sap_gui_scripting_api.md#L6090), [Example](Z-README/sap_gui_scripting_api.md#L6094), [Methods](Z-README/sap_gui_scripting_api.md#L6099), [Properties](Z-README/sap_gui_scripting_api.md#L6163) |
| 1.2.12 | [GuiComboBox Object](Z-README/sap_gui_scripting_api.md#L6274-L6619) | Page 75 | [L6274-L6619](Z-README/sap_gui_scripting_api.md#L6274-L6619) | [Description](Z-README/sap_gui_scripting_api.md#L6276), [Methods](Z-README/sap_gui_scripting_api.md#L6290), [Properties](Z-README/sap_gui_scripting_api.md#L6322) |
| 1.2.13 | [GuiComboBoxControl Object](Z-README/sap_gui_scripting_api.md#L6620-L6880) | Page 79 | [L6620-L6880](Z-README/sap_gui_scripting_api.md#L6620-L6880) | [Methods](Z-README/sap_gui_scripting_api.md#L6622), [Properties](Z-README/sap_gui_scripting_api.md#L6682) |
| 1.2.14 | [GuiComboBoxEntry Object](Z-README/sap_gui_scripting_api.md#L6881-L6921) | Page 81 | [L6881-L6921](Z-README/sap_gui_scripting_api.md#L6881-L6921) | [Description](Z-README/sap_gui_scripting_api.md#L6883), [Properties](Z-README/sap_gui_scripting_api.md#L6890) |
| 1.2.15 | [GuiComponent Object](Z-README/sap_gui_scripting_api.md#L6922-L7022) | Page 82 | [L6922-L7022](Z-README/sap_gui_scripting_api.md#L6922-L7022) | [Description](Z-README/sap_gui_scripting_api.md#L6924), [Properties](Z-README/sap_gui_scripting_api.md#L6930) |
| 1.2.16 | [GuiComponentCollection Collection](Z-README/sap_gui_scripting_api.md#L7023-L7156) | Page 83 | [L7023-L7156](Z-README/sap_gui_scripting_api.md#L7023-L7156) | [Description](Z-README/sap_gui_scripting_api.md#L7025), [Methods](Z-README/sap_gui_scripting_api.md#L7034), [Properties](Z-README/sap_gui_scripting_api.md#L7084) |
| 1.2.17 | [GuiConnection Object](Z-README/sap_gui_scripting_api.md#L7157-L7337) | Page 85 | [L7157-L7337](Z-README/sap_gui_scripting_api.md#L7157-L7337) | [Description](Z-README/sap_gui_scripting_api.md#L7159), [Remarks](Z-README/sap_gui_scripting_api.md#L7169), [Methods](Z-README/sap_gui_scripting_api.md#L7183), [Properties](Z-README/sap_gui_scripting_api.md#L7224) |
| 1.2.18 | [GuiContainer Object](Z-README/sap_gui_scripting_api.md#L7338-L7424) | Page 87 | [L7338-L7424](Z-README/sap_gui_scripting_api.md#L7338-L7424) | [Description](Z-README/sap_gui_scripting_api.md#L7340), [Methods](Z-README/sap_gui_scripting_api.md#L7348), [Properties](Z-README/sap_gui_scripting_api.md#L7383) |
| 1.2.19 | [GuiContainerShell Object](Z-README/sap_gui_scripting_api.md#L7425-L7574) | Page 88 | [L7425-L7574](Z-README/sap_gui_scripting_api.md#L7425-L7574) | [Description](Z-README/sap_gui_scripting_api.md#L7427), [Methods](Z-README/sap_gui_scripting_api.md#L7433), [Properties](Z-README/sap_gui_scripting_api.md#L7472) |
| 1.2.20 | [GuiCTextField Object](Z-README/sap_gui_scripting_api.md#L7575-L7757) | Page 90 | [L7575-L7757](Z-README/sap_gui_scripting_api.md#L7575-L7757) | [Description](Z-README/sap_gui_scripting_api.md#L7577), [Example](Z-README/sap_gui_scripting_api.md#L7589), [Methods](Z-README/sap_gui_scripting_api.md#L7597), [Properties](Z-README/sap_gui_scripting_api.md#L7617) |
| 1.2.21 | [GuiCustomControl Object](Z-README/sap_gui_scripting_api.md#L7758-L7931) | Page 92 | [L7758-L7931](Z-README/sap_gui_scripting_api.md#L7758-L7931) | [Description](Z-README/sap_gui_scripting_api.md#L7760), [Methods](Z-README/sap_gui_scripting_api.md#L7773), [Properties](Z-README/sap_gui_scripting_api.md#L7809) |
| 1.2.22 | [GuiDialogShell Object](Z-README/sap_gui_scripting_api.md#L7932-L8098) | Page 95 | [L7932-L8098](Z-README/sap_gui_scripting_api.md#L7932-L8098) | [Description](Z-README/sap_gui_scripting_api.md#L7934), [Example](Z-README/sap_gui_scripting_api.md#L7942), [Methods](Z-README/sap_gui_scripting_api.md#L7944), [Properties](Z-README/sap_gui_scripting_api.md#L7997) |
| 1.2.23 | [GuiDockShell Object](Z-README/sap_gui_scripting_api.md#L8099-L8277) | Page 97 | [L8099-L8277](Z-README/sap_gui_scripting_api.md#L8099-L8277) | [Description](Z-README/sap_gui_scripting_api.md#L8101), [Methods](Z-README/sap_gui_scripting_api.md#L8109), [Properties](Z-README/sap_gui_scripting_api.md#L8152) |
| 1.2.24 | [GuiEAIViewer2D Object](Z-README/sap_gui_scripting_api.md#L8278-L8500) | Page 100 | [L8278-L8500](Z-README/sap_gui_scripting_api.md#L8278-L8500) | [Description](Z-README/sap_gui_scripting_api.md#L8280), [Methods](Z-README/sap_gui_scripting_api.md#L8290), [Properties](Z-README/sap_gui_scripting_api.md#L8347) |
| 1.2.25 | [GuiEAIViewer3D Object](Z-README/sap_gui_scripting_api.md#L8501-L8674) | Page 102 | [L8501-L8674](Z-README/sap_gui_scripting_api.md#L8501-L8674) | [Methods](Z-README/sap_gui_scripting_api.md#L8507), [Properties](Z-README/sap_gui_scripting_api.md#L8561) |
| 1.2.26 | [GuiEnum Object](Z-README/sap_gui_scripting_api.md#L8675-L8701) | Page 105 | [L8675-L8701](Z-README/sap_gui_scripting_api.md#L8675-L8701) | [Methods](Z-README/sap_gui_scripting_api.md#L8677) |
| 1.2.27 | [GuiFrameWindow Object](Z-README/sap_gui_scripting_api.md#L8702-L9373) | Page 105 | [L8702-L9373](Z-README/sap_gui_scripting_api.md#L8702-L9373) | [Description](Z-README/sap_gui_scripting_api.md#L8704), [Methods](Z-README/sap_gui_scripting_api.md#L8717), [Properties](Z-README/sap_gui_scripting_api.md#L9163) |
| 1.2.28 | [GuiGOSShell Object](Z-README/sap_gui_scripting_api.md#L9374-L9516) | Page 112 | [L9374-L9516](Z-README/sap_gui_scripting_api.md#L9374-L9516) | [Description](Z-README/sap_gui_scripting_api.md#L9376), [Example](Z-README/sap_gui_scripting_api.md#L9382), [Methods](Z-README/sap_gui_scripting_api.md#L9387), [Properties](Z-README/sap_gui_scripting_api.md#L9423) |
| 1.2.29 | [GuiGraphAdapt Object](Z-README/sap_gui_scripting_api.md#L9517-L9702) | Page 114 | [L9517-L9702](Z-README/sap_gui_scripting_api.md#L9517-L9702) | [Description](Z-README/sap_gui_scripting_api.md#L9519), [Remarks](Z-README/sap_gui_scripting_api.md#L9528), [Methods](Z-README/sap_gui_scripting_api.md#L9542), [Properties](Z-README/sap_gui_scripting_api.md#L9592) |
| 1.2.30 | [GuiGridView Object](Z-README/sap_gui_scripting_api.md#L9703-L11506) | Page 117 | [L9703-L11506](Z-README/sap_gui_scripting_api.md#L9703-L11506) | [Description](Z-README/sap_gui_scripting_api.md#L9705), [Example](Z-README/sap_gui_scripting_api.md#L9711), [Methods](Z-README/sap_gui_scripting_api.md#L9716), [Properties](Z-README/sap_gui_scripting_api.md#L11183) |
| 1.2.31 | [GuiHTMLViewer Object](Z-README/sap_gui_scripting_api.md#L11507-L11832) | Page 133 | [L11507-L11832](Z-README/sap_gui_scripting_api.md#L11507-L11832) | [Description](Z-README/sap_gui_scripting_api.md#L11512), [Methods](Z-README/sap_gui_scripting_api.md#L11518), [Properties](Z-README/sap_gui_scripting_api.md#L11713) |
| 1.2.32 | [GuiInputFieldControl Object](Z-README/sap_gui_scripting_api.md#L11833-L12110) | Page 137 | [L11833-L12110](Z-README/sap_gui_scripting_api.md#L11833-L12110) | [Methods](Z-README/sap_gui_scripting_api.md#L11835), [Properties](Z-README/sap_gui_scripting_api.md#L11899) |
| 1.2.33 | [GuiLabel Object](Z-README/sap_gui_scripting_api.md#L12111-L12883) | Page 140 | [L12111-L12883](Z-README/sap_gui_scripting_api.md#L12111-L12883) | [Description](Z-README/sap_gui_scripting_api.md#L12113), [Methods](Z-README/sap_gui_scripting_api.md#L12122), [Properties](Z-README/sap_gui_scripting_api.md#L12602) |
| 1.2.34 | [GuiMainWindow Object](Z-README/sap_gui_scripting_api.md#L12884-L13243) | Page 148 | [L12884-L13243](Z-README/sap_gui_scripting_api.md#L12884-L13243) | [Description](Z-README/sap_gui_scripting_api.md#L12886), [Methods](Z-README/sap_gui_scripting_api.md#L12895), [Table GUI_FKEY](Z-README/sap_gui_scripting_api.md#L13048), [Properties](Z-README/sap_gui_scripting_api.md#L13052) |
| 1.2.34.1 | [Table GUI_FKEY](Z-README/sap_gui_scripting_api.md#L13244-L13389) | Page 152 | [L13244-L13389](Z-README/sap_gui_scripting_api.md#L13244-L13389) | - |
| 1.2.35 | [GuiMap Object](Z-README/sap_gui_scripting_api.md#L13390-L13563) | Page 154 | [L13390-L13563](Z-README/sap_gui_scripting_api.md#L13390-L13563) | [Description](Z-README/sap_gui_scripting_api.md#L13392), [Methods](Z-README/sap_gui_scripting_api.md#L13396), [Properties](Z-README/sap_gui_scripting_api.md#L13450) |
| 1.2.36 | [GuiMenu Object](Z-README/sap_gui_scripting_api.md#L13564-L13690) | Page 157 | [L13564-L13690](Z-README/sap_gui_scripting_api.md#L13564-L13690) | [Description](Z-README/sap_gui_scripting_api.md#L13566), [Methods](Z-README/sap_gui_scripting_api.md#L13574), [Properties](Z-README/sap_gui_scripting_api.md#L13620) |
| 1.2.37 | [GuiMenubar Object](Z-README/sap_gui_scripting_api.md#L13691-L13815) | Page 158 | [L13691-L13815](Z-README/sap_gui_scripting_api.md#L13691-L13815) | [Description](Z-README/sap_gui_scripting_api.md#L13693), [Methods](Z-README/sap_gui_scripting_api.md#L13702), [Properties](Z-README/sap_gui_scripting_api.md#L13738) |
| 1.2.38 | [GuiMessageWindow](Z-README/sap_gui_scripting_api.md#L13816-L14045) | Page 160 | [L13816-L14045](Z-README/sap_gui_scripting_api.md#L13816-L14045) | [Methods](Z-README/sap_gui_scripting_api.md#L13831), [Properties](Z-README/sap_gui_scripting_api.md#L13848) |
| 1.2.39 | [GuiModalWindow Object](Z-README/sap_gui_scripting_api.md#L14046-L14300) | Page 163 | [L14046-L14300](Z-README/sap_gui_scripting_api.md#L14046-L14300) | [Description](Z-README/sap_gui_scripting_api.md#L14048), [Methods](Z-README/sap_gui_scripting_api.md#L14054), [Properties](Z-README/sap_gui_scripting_api.md#L14141) |
| 1.2.40 | [GuiNetChart Object](Z-README/sap_gui_scripting_api.md#L14301-L14549) | Page 166 | [L14301-L14549](Z-README/sap_gui_scripting_api.md#L14301-L14549) | [Description](Z-README/sap_gui_scripting_api.md#L14303), [Methods](Z-README/sap_gui_scripting_api.md#L14311), [Properties](Z-README/sap_gui_scripting_api.md#L14420) |
| 1.2.41 | [GuiOfficeIntegration Object](Z-README/sap_gui_scripting_api.md#L14550-L14851) | Page 169 | [L14550-L14851](Z-README/sap_gui_scripting_api.md#L14550-L14851) | [Methods](Z-README/sap_gui_scripting_api.md#L14552), [Properties](Z-README/sap_gui_scripting_api.md#L14717) |
| 1.2.42 | [GuiOkCodeField Object](Z-README/sap_gui_scripting_api.md#L14852-L14980) | Page 172 | [L14852-L14980](Z-README/sap_gui_scripting_api.md#L14852-L14980) | [Description](Z-README/sap_gui_scripting_api.md#L14854), [Example](Z-README/sap_gui_scripting_api.md#L14864), [Methods](Z-README/sap_gui_scripting_api.md#L14869), [Properties](Z-README/sap_gui_scripting_api.md#L14896) |
| 1.2.43 | [GuiPasswordField Object](Z-README/sap_gui_scripting_api.md#L14981-L15150) | Page 174 | [L14981-L15150](Z-README/sap_gui_scripting_api.md#L14981-L15150) | [Description](Z-README/sap_gui_scripting_api.md#L14983), [Methods](Z-README/sap_gui_scripting_api.md#L15004), [Properties](Z-README/sap_gui_scripting_api.md#L15024) |
| 1.2.44 | [GuiPicture Object](Z-README/sap_gui_scripting_api.md#L15151-L15528) | Page 176 | [L15151-L15528](Z-README/sap_gui_scripting_api.md#L15151-L15528) | [Description](Z-README/sap_gui_scripting_api.md#L15153), [Methods](Z-README/sap_gui_scripting_api.md#L15159), [Properties](Z-README/sap_gui_scripting_api.md#L15323) |
| 1.2.45 | [GuiRadioButton Object](Z-README/sap_gui_scripting_api.md#L15529-L15807) | Page 180 | [L15529-L15807](Z-README/sap_gui_scripting_api.md#L15529-L15807) | [Description](Z-README/sap_gui_scripting_api.md#L15531), [Methods](Z-README/sap_gui_scripting_api.md#L15540), [Properties](Z-README/sap_gui_scripting_api.md#L15573) |
| 1.2.46 | [GuiSapChart Object](Z-README/sap_gui_scripting_api.md#L15808-L15976) | Page 184 | [L15808-L15976](Z-README/sap_gui_scripting_api.md#L15808-L15976) | [Description](Z-README/sap_gui_scripting_api.md#L15810), [Methods](Z-README/sap_gui_scripting_api.md#L15816), [Properties](Z-README/sap_gui_scripting_api.md#L15866) |
| 1.2.47 | [GuiScrollbar Object](Z-README/sap_gui_scripting_api.md#L15977-L16045) | Page 186 | [L15977-L16045](Z-README/sap_gui_scripting_api.md#L15977-L16045) | [Description](Z-README/sap_gui_scripting_api.md#L15979), [Properties](Z-README/sap_gui_scripting_api.md#L15983) |
| 1.2.48 | [GuiScrollContainer Object](Z-README/sap_gui_scripting_api.md#L16046-L16206) | Page 187 | [L16046-L16206](Z-README/sap_gui_scripting_api.md#L16046-L16206) | [Description](Z-README/sap_gui_scripting_api.md#L16048), [Methods](Z-README/sap_gui_scripting_api.md#L16058), [Properties](Z-README/sap_gui_scripting_api.md#L16097) |
| 1.2.49 | [GuiSession Object](Z-README/sap_gui_scripting_api.md#L16207-L17539) | Page 189 | [L16207-L17539](Z-README/sap_gui_scripting_api.md#L16207-L17539) | [Description](Z-README/sap_gui_scripting_api.md#L16209), [Remarks](Z-README/sap_gui_scripting_api.md#L16219), [Methods](Z-README/sap_gui_scripting_api.md#L16235), [Properties](Z-README/sap_gui_scripting_api.md#L16668), [Events](Z-README/sap_gui_scripting_api.md#L17084) |
| 1.2.50 | [GuiSessionInfo Object](Z-README/sap_gui_scripting_api.md#L17540-L17935) | Page 203 | [L17540-L17935](Z-README/sap_gui_scripting_api.md#L17540-L17935) | [Description](Z-README/sap_gui_scripting_api.md#L17542), [Properties](Z-README/sap_gui_scripting_api.md#L17553) |
| 1.2.51 | [GuiShell Object](Z-README/sap_gui_scripting_api.md#L17936-L18190) | Page 207 | [L17936-L18190](Z-README/sap_gui_scripting_api.md#L17936-L18190) | [Description](Z-README/sap_gui_scripting_api.md#L17938), [Methods](Z-README/sap_gui_scripting_api.md#L17944), [Properties](Z-README/sap_gui_scripting_api.md#L18031) |
| 1.2.52 | [GuiSimpleContainer Object](Z-README/sap_gui_scripting_api.md#L18191-L18494) | Page 210 | [L18191-L18494](Z-README/sap_gui_scripting_api.md#L18191-L18494) | [Description](Z-README/sap_gui_scripting_api.md#L18193), [Methods](Z-README/sap_gui_scripting_api.md#L18201), [Properties](Z-README/sap_gui_scripting_api.md#L18280) |
| 1.2.53 | [GuiSplit Object](Z-README/sap_gui_scripting_api.md#L18495-L18828) | Page 213 | [L18495-L18828](Z-README/sap_gui_scripting_api.md#L18495-L18828) | [Description](Z-README/sap_gui_scripting_api.md#L18497), [Methods](Z-README/sap_gui_scripting_api.md#L18504), [Properties](Z-README/sap_gui_scripting_api.md#L18658) |
| 1.2.54 | [GuiSplitterContainer Object](Z-README/sap_gui_scripting_api.md#L18829-L19003) | Page 217 | [L18829-L19003](Z-README/sap_gui_scripting_api.md#L18829-L19003) | [Description](Z-README/sap_gui_scripting_api.md#L18831), [Methods](Z-README/sap_gui_scripting_api.md#L18839), [Properties](Z-README/sap_gui_scripting_api.md#L18893) |
| 1.2.55 | [GuiStage Object](Z-README/sap_gui_scripting_api.md#L19004-L19203) | Page 219 | [L19004-L19203](Z-README/sap_gui_scripting_api.md#L19004-L19203) | [Description](Z-README/sap_gui_scripting_api.md#L19006), [Methods](Z-README/sap_gui_scripting_api.md#L19013), [Properties](Z-README/sap_gui_scripting_api.md#L19093) |
| 1.2.56 | [GuiStatusbar Object](Z-README/sap_gui_scripting_api.md#L19204-L19586) | Page 222 | [L19204-L19586](Z-README/sap_gui_scripting_api.md#L19204-L19586) | [Description](Z-README/sap_gui_scripting_api.md#L19206), [Methods](Z-README/sap_gui_scripting_api.md#L19216), [Properties](Z-README/sap_gui_scripting_api.md#L19310) |
| 1.2.57 | [GuiStatusBarLink](Z-README/sap_gui_scripting_api.md#L19587-L19710) | Page 227 | [L19587-L19710](Z-README/sap_gui_scripting_api.md#L19587-L19710) | [Methods](Z-README/sap_gui_scripting_api.md#L19599), [Properties](Z-README/sap_gui_scripting_api.md#L19622) |
| 1.2.58 | [GuiStatusPane Object](Z-README/sap_gui_scripting_api.md#L19711-L19846) | Page 228 | [L19711-L19846](Z-README/sap_gui_scripting_api.md#L19711-L19846) | [Methods](Z-README/sap_gui_scripting_api.md#L19726), [Properties](Z-README/sap_gui_scripting_api.md#L19743) |
| 1.2.59 | [GuiTab Object](Z-README/sap_gui_scripting_api.md#L19847-L20007) | Page 230 | [L19847-L20007](Z-README/sap_gui_scripting_api.md#L19847-L20007) | [Description](Z-README/sap_gui_scripting_api.md#L19849), [Methods](Z-README/sap_gui_scripting_api.md#L19858), [Properties](Z-README/sap_gui_scripting_api.md#L19917) |
| 1.2.60 | [GuiTableColumn Collection](Z-README/sap_gui_scripting_api.md#L20008-L20185) | Page 232 | [L20008-L20185](Z-README/sap_gui_scripting_api.md#L20008-L20185) | [Description](Z-README/sap_gui_scripting_api.md#L20010), [Methods](Z-README/sap_gui_scripting_api.md#L20017), [Properties](Z-README/sap_gui_scripting_api.md#L20067) |
| 1.2.61 | [GuiTableControl Object](Z-README/sap_gui_scripting_api.md#L20186-L20613) | Page 234 | [L20186-L20613](Z-README/sap_gui_scripting_api.md#L20186-L20613) | [Description](Z-README/sap_gui_scripting_api.md#L20188), [Methods](Z-README/sap_gui_scripting_api.md#L20199), [Properties](Z-README/sap_gui_scripting_api.md#L20349) |
| 1.2.62 | [GuiTableRow Collection](Z-README/sap_gui_scripting_api.md#L20614-L20748) | Page 239 | [L20614-L20748](Z-README/sap_gui_scripting_api.md#L20614-L20748) | [Description](Z-README/sap_gui_scripting_api.md#L20616), [Methods](Z-README/sap_gui_scripting_api.md#L20620), [Properties](Z-README/sap_gui_scripting_api.md#L20673) |
| 1.2.63 | [GuiTabStrip Object](Z-README/sap_gui_scripting_api.md#L20749-L20969) | Page 240 | [L20749-L20969](Z-README/sap_gui_scripting_api.md#L20749-L20969) | [Description](Z-README/sap_gui_scripting_api.md#L20751), [Example](Z-README/sap_gui_scripting_api.md#L20760), [Methods](Z-README/sap_gui_scripting_api.md#L20772), [Properties](Z-README/sap_gui_scripting_api.md#L20815) |
| 1.2.64 | [GuiTextedit Object](Z-README/sap_gui_scripting_api.md#L20970-L21520) | Page 244 | [L20970-L21520](Z-README/sap_gui_scripting_api.md#L20970-L21520) | [Description](Z-README/sap_gui_scripting_api.md#L20972), [Methods](Z-README/sap_gui_scripting_api.md#L20980), [Properties](Z-README/sap_gui_scripting_api.md#L21248) |
| 1.2.65 | [GuiTextField](Z-README/sap_gui_scripting_api.md#L21521-L21907) | Page 250 | [L21521-L21907](Z-README/sap_gui_scripting_api.md#L21521-L21907) | [Description](Z-README/sap_gui_scripting_api.md#L21523), [Methods](Z-README/sap_gui_scripting_api.md#L21529), [Properties](Z-README/sap_gui_scripting_api.md#L21607) |
| 1.2.66 | [GuiTitlebar Object](Z-README/sap_gui_scripting_api.md#L21908-L22027) | Page 254 | [L21908-L22027](Z-README/sap_gui_scripting_api.md#L21908-L22027) | [Description](Z-README/sap_gui_scripting_api.md#L21910), [Remarks](Z-README/sap_gui_scripting_api.md#L21916), [Methods](Z-README/sap_gui_scripting_api.md#L21920), [Properties](Z-README/sap_gui_scripting_api.md#L21963) |
| 1.2.67 | [GuiToolbar Object](Z-README/sap_gui_scripting_api.md#L22028-L22235) | Page 256 | [L22028-L22235](Z-README/sap_gui_scripting_api.md#L22028-L22235) | [Description](Z-README/sap_gui_scripting_api.md#L22030), [Methods](Z-README/sap_gui_scripting_api.md#L22119), [Properties](Z-README/sap_gui_scripting_api.md#L22158) |
| 1.2.68 | [GuiToolbarControl](Z-README/sap_gui_scripting_api.md#L22236-L22569) | Page 258 | [L22236-L22569](Z-README/sap_gui_scripting_api.md#L22236-L22569) | [Description](Z-README/sap_gui_scripting_api.md#L22243), [Methods](Z-README/sap_gui_scripting_api.md#L22245), [Properties](Z-README/sap_gui_scripting_api.md#L22439) |
| 1.2.69 | [GuiTree Object](Z-README/sap_gui_scripting_api.md#L22570-L23835) | Page 263 | [L22570-L23835](Z-README/sap_gui_scripting_api.md#L22570-L23835) | [Example](Z-README/sap_gui_scripting_api.md#L22572), [Methods](Z-README/sap_gui_scripting_api.md#L22594), [Properties](Z-README/sap_gui_scripting_api.md#L23641) |
| 1.2.70 | [GuiUserArea Object](Z-README/sap_gui_scripting_api.md#L23836-L24054) | Page 276 | [L23836-L24054](Z-README/sap_gui_scripting_api.md#L23836-L24054) | [Description](Z-README/sap_gui_scripting_api.md#L23838), [Methods](Z-README/sap_gui_scripting_api.md#L23853), [Properties](Z-README/sap_gui_scripting_api.md#L23946) |
| 1.2.71 | [GuiUtils Object](Z-README/sap_gui_scripting_api.md#L24055-L24338) | Page 279 | [L24055-L24338](Z-README/sap_gui_scripting_api.md#L24055-L24338) | [Methods](Z-README/sap_gui_scripting_api.md#L24057), [Properties](Z-README/sap_gui_scripting_api.md#L24170) |
| 1.2.72 | [GuiVComponent Object](Z-README/sap_gui_scripting_api.md#L24339-L24785) | Page 281 | [L24339-L24785](Z-README/sap_gui_scripting_api.md#L24339-L24785) | [Methods](Z-README/sap_gui_scripting_api.md#L24350), [Properties](Z-README/sap_gui_scripting_api.md#L24572) |
| 1.2.73 | [GuiVContainer Object](Z-README/sap_gui_scripting_api.md#L24786-L25035) | Page 286 | [L24786-L25035](Z-README/sap_gui_scripting_api.md#L24786-L25035) | [Description](Z-README/sap_gui_scripting_api.md#L24788), [Methods](Z-README/sap_gui_scripting_api.md#L24798), [Properties](Z-README/sap_gui_scripting_api.md#L24942) |
| 1.2.74 | [GuiVHViewSwitch Object](Z-README/sap_gui_scripting_api.md#L25036-L25176) | Page 288 | [L25036-L25176](Z-README/sap_gui_scripting_api.md#L25036-L25176) | [Description](Z-README/sap_gui_scripting_api.md#L25038), [Methods](Z-README/sap_gui_scripting_api.md#L25074), [Properties](Z-README/sap_gui_scripting_api.md#L25092) |

---

## 4. 事件与回调 (Events Index - Section 1.3)

完整事件列表定义位于 [sap_gui_scripting_api.md#L25177-L25666](Z-README/sap_gui_scripting_api.md#L25177-L25666) (Page 291-296)。

| 事件名称 (Event Name) | 说明 | 行号定位 |
| :--- | :--- | :--- |
| **CreateSession** | 当新 Session 创建时触发 | [L3830](Z-README/sap_gui_scripting_api.md#L3830) / [L25177](Z-README/sap_gui_scripting_api.md#L25177) |
| **DestroySession** | Session 销毁前触发 | [L3830](Z-README/sap_gui_scripting_api.md#L3830) / [L25177](Z-README/sap_gui_scripting_api.md#L25177) |
| **Change** | 录制模式下界面控件变动触发 (核心录制事件) | [L17084](Z-README/sap_gui_scripting_api.md#L17084) / [L25535](Z-README/sap_gui_scripting_api.md#L25535) |
| **StartRequest** | 服务器通讯锁定前触发 | [L17084](Z-README/sap_gui_scripting_api.md#L17084) / [L25177](Z-README/sap_gui_scripting_api.md#L25177) |
| **EndRequest** | 服务器通讯解锁后触发 | [L17084](Z-README/sap_gui_scripting_api.md#L17084) / [L25177](Z-README/sap_gui_scripting_api.md#L25177) |
| **FocusChanged** | 焦点切换触发 | [L17084](Z-README/sap_gui_scripting_api.md#L17084) / [L25177](Z-README/sap_gui_scripting_api.md#L25177) |
| **Hit** | 开启侦测(Spy)模式下点击元素触发 | [L17084](Z-README/sap_gui_scripting_api.md#L17084) / [L25177](Z-README/sap_gui_scripting_api.md#L25177) |

---

## 5. 枚举与常量表 (Enumerations Index - Section 1.4)

枚举与常量位于 [sap_gui_scripting_api.md#L25667-L27176](Z-README/sap_gui_scripting_api.md#L25667-L27176) (Page 297-316)。

| 章节号 | 枚举名称 (Enumeration) | 作用描述 | PDF页码 | 行号定位 |
| :--- | :--- | :--- | :--- | :--- |
| 1.4.1 | **GuiComponentType** | 控件类型数值映射表 (例如 GuiButton=40) | Page 297 | [L25669-L25781](Z-README/sap_gui_scripting_api.md#L25669-L25781) |
| 1.4.2 | **GuiErrorType** | 脚本错误代码与描述 (错误码601-1000) | Page 298 | [L25782-L25891](Z-README/sap_gui_scripting_api.md#L25782-L25891) |
| 1.4.3 | **GuiEventType** | 内部事件类型代码表 | Page 300 | [L25892-L25938](Z-README/sap_gui_scripting_api.md#L25892-L25938) |
| 1.4.4 | **GuiImageType** | 图像格式类型 (BMP=0, JPEG=1, PNG/GIF=2) | Page 301 | [L25939-L25952](Z-README/sap_gui_scripting_api.md#L25939-L25952) |
| 1.4.5 | **GuiMagicDispIDs** | COM 调度 DispID 魔数列表 (优化性能) | Page 301 | [L25953-L27025](Z-README/sap_gui_scripting_api.md#L25953-L27025) |
| 1.4.6 | **GuiMessageBoxOption** | 弹窗按钮配置选项 (OK, OKCANCEL, YESNO) | Page 314 | [L27026-L27055](Z-README/sap_gui_scripting_api.md#L27026-L27055) |
| 1.4.7 | **GuiMessageBoxResult** | 弹窗返回值 (CANCEL=0, OK=1, YES=2, NO=3) | Page 314 | [L27056-L27098](Z-README/sap_gui_scripting_api.md#L27056-L27098) |
| 1.4.8 | **GuiMessageBoxType** | 弹窗图标类型 (INFO=0, QUESTION=1, WARNING=2, ERROR=3) | Page 315 | [L27099-L27144](Z-README/sap_gui_scripting_api.md#L27099-L27144) |
| 1.4.9 | **GuiScrollbarType** | 滚动条类型 (Horizontal=2, Vertical=1) | Page 315 | [L27145-L27159](Z-README/sap_gui_scripting_api.md#L27145-L27159) |
| 1.4.10 | **GuiTableSelectionType**| 表格选择模式 (NONE=0, SINGLE=1, MULTIPLE=2) | Page 316 | [L27160-L27176](Z-README/sap_gui_scripting_api.md#L27160-L27176) |

---

## 6. ROT 访问辅助接口 (ROT Helpers - Sections 2 & 3)

- **[2.1 SapGuiAuto Object](Z-README/sap_gui_scripting_api.md#L27195-L27262)** (Page 317, [L27195-L27262](Z-README/sap_gui_scripting_api.md#L27195-L27262))
  - 从 Windows Running Object Table (ROT) 获取已运行的 SAP GUI 进程对象。
  - 核心方法: `GetScriptingEngine()` 返回 `GuiApplication` 实例。
- **[3.1 CSapROTWrapper Object](Z-README/sap_gui_scripting_api.md#L27303-L27409)** (Page 319, [L27303-L27409](Z-README/sap_gui_scripting_api.md#L27303-L27409))
  - 针对 AutoIt、JAWS 等无法直接读取 ROT 的脚本引擎提供的 COM 包装器 (saprotwr.dll)。
  - 核心方法: `GetROTEntry("SAPGUI")`。
