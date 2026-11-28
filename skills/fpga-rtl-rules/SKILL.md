---
name: fpga-rtl-rules
description: "用于 FSK 规范下 Verilog/SystemVerilog RTL 编写、修改与静态源码审阅；Vivado 原生展开/Lint、仿真和时序执行由宿主已有对应能力承担。"
---

# fpga-rtl-rules

提供 RTL 编写指导及用户要求的局部修改。只要求指导时不写回源码。依据当前工程与规格确认语言、接口、参数、时钟复位和握手契约；格式整理不改变这些契约。

## 必须遵守

- 已有文件仅纳入顶部唯一 `Author : FSK` 的自有 RTL；不匹配、缺失及厂商/生成/历史文件记范围外，不改作者扩大范围。新文件采用 FSK 作者字段，其他元数据依项目事实。
- 一个 always 家族过程只写一个模块级基信号；固定宽度端口的常量复制先提取具名常量。
- 模块和包强制十节，独立 SystemVerilog 接口使用六节。按规定顺序设置章节，空节写 `// None.`。固定列位、4 空格、128 显示列及中文功能注释均为硬性规定。
- 使用实际 HDL 方言；不把 SystemVerilog 语法加进 Verilog-2001。不伪造验证结果，`skipped/review/unresolved` 不算通过。

## 只读取当前任务需要的文件

不要预读整个 references 或递归输出所有规则。拆分只改变读取粒度，未加载规则不等于豁免；发现相关对象时再查对应细则。完整审查按主题分批记录已查和待查项。

| 当前任务 | 读取内容 |
| --- | --- |
| 新建模块或需要模板 | [编写要点与模板入口](references/authoring.md)，再读其中一个对应方言的模板 |
| 修改 always、复位或状态机 | [过程与复位（V9 等）](references/rules/rtl-constructs.md#v9-单一过程驱动目标)，按相关规则小节阅读 |
| 修改端口连接或实例 | [连接表达式（V21 等）](references/rules/rtl-constructs.md#v21-端口连接表达式)，实例排版见同专题 |
| 排版、命名、注释或其他规则 | 在[主题导航](references/topics.md)按对象或规则 ID 定位，只读命中的主题 |
| 位宽、握手、CDC 等功能疑点 | [正确性审查](references/rtl-review.md)；需要外部验证时读[验证交接](references/verification-handoff.md) |
| 已确认 AMD 目标，涉及专用资源 | [AMD 资源与原语](references/amd-resources.md)，按实际器件和工具版本核对 |
| 需要规则自检 | [核心检查和完整检查](references/format-tidy.md)，仅查文件卫生见[轻量检查](references/mechanical-checks.md) |
| 范围、例外或检查报告有歧义 | [范围与结果约定](references/scope-and-results.md) |

新建或修改 RTL 文件后，宿主有 Python 3.10 或更新版本时，按[工具说明](references/format-tidy.md)对本次改动文件运行只读 `core` 检查。交付前处理已确认的违规，并记录仍待确认的项目。

```text
python -B "<skill>/tools/format_tidy/fpga_rtl_format_check/fpga_rtl_format_check_all.py" --profile core --json --root "<project>" "<edited-rtl-file>"
```

路径使用实际技能目录和工程根。仅提供 `python3` 的环境用 `python3` 执行同一命令。

交付时说明实际修改、适用规则和未确认项，分别描述编写状态与验证证据。此 skill 不安装工具、不启动服务，也不执行仿真、综合、实现或上板。
