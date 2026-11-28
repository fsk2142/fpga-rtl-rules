# FSK FPGA Workbench

面向 FSK FPGA 子系统的 Antigravity 插件。核心 RTL Skill 可独立用在支持 Agent Skills 的宿主。

## 技能

| 入口 | 功能 |
| --- | --- |
| `/fpga-rtl-rules` | 编写、修改和静态检查 RTL，按需运行 24 条核心检查或完整规则集 |
| `/fpga-module-scaffold` | 生成带模块标记、RTL、规格、综合和验证的模块骨架 |
| `/fpga-verif-flow` | QuestaSim 双 testbench、功能或结构覆盖及验证文档 |
| `/fpga-synth-audit` | Vivado OOC 综合、XDC、CDC 和综合报告 |
| `/fpga-handoff-release` | 板级参考工程检查、README 和 HANDOFF |

## 本地验证与使用

从本目录的上一级运行以下命令。自动 RTL 检查与脚手架需要 Python 3.10 或更新版本。运行 EDA 验证时使用本机已安装的 QuestaSim 或 Vivado。

```powershell
agy plugin validate --strict ./fsk-fpga-workbench
agy plugin install ./fsk-fpga-workbench
```

Antigravity 在 `write_to_file`、`replace_file_content` 或 `multi_replace_file_content` 成功编辑自有 RTL 后运行只读 `core` 检查。有严重发现时，下一次模型调用通过 `PreInvocation` 接收文件、规则、行号和原因。记录在会话专属产物目录中一次性传递。缺少可用的会话目录时诊断写到标准错误。用终端或其它编辑方式修改文件后，按[核心 Skill 的工具说明](skills/fpga-rtl-rules/references/format-tidy.md)运行检查。在 Codex 中可单独使用 [fpga-rtl-rules](skills/fpga-rtl-rules/SKILL.md)，其他技能同样按各自目录装载。

### 模块生成

```powershell
python .\skills\fpga-module-scaffold\scripts\scaffold_module.py --subsystem "C:\Work\demo" --name pulse_counter --clock i_clk=8
```

模块标记与四个目录跟随模块版本。规格位于 `spec/`，验证和综合运行各自保留证据。已有项目优先使用自己的清单、约束和仿真库。

[Antigravity 插件格式](https://antigravity.google/docs/build-plugins/) · [生命周期钩子](https://antigravity.google/docs/hooks/)
