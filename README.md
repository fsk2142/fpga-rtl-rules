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

## 多宿主装载

自动 RTL 检查、手动 `core` 检查和脚手架需要 Python 3.10 或更新版本。运行 EDA 验证时使用本机已安装的 QuestaSim 或 Vivado。

### Antigravity

从插件目录的上一级执行以下命令。在 Linux 或 macOS 中保留 `scripts/run_rtl_hook.cmd` 的执行权限。从保留 Unix 权限的 ZIP 或 Git 工作区安装，必要时可在插件根目录执行 `chmod +x scripts/run_rtl_hook.cmd`。

```powershell
agy plugin validate --strict ./fsk-fpga-workbench
agy plugin install ./fsk-fpga-workbench
```

Antigravity 在 `write_to_file`、`replace_file_content` 或 `multi_replace_file_content` 成功编辑自有 RTL 后运行只读 `core` 检查。启动脚本静默查找合适的 Python，选中后才把事件 JSON 交给处理器。没有可用解释器时自动检查跳过。有严重发现时，下一次模型调用通过 `PreInvocation` 接收文件、规则、行号和原因。记录在会话专属产物目录中一次性传递。缺少可用的会话目录时诊断写到标准错误。用终端或其它编辑方式修改文件后，按[核心 Skill 的工具说明](skills/fpga-rtl-rules/references/format-tidy.md)运行检查。

### Codex 与 DeepSeek Harness

将 `skills/` 内所需技能的完整目录复制到目标工程的 `.agents/skills/`，保持五个目录的同级结构。仅需 RTL 指导时可单独复制 `fpga-rtl-rules/`；使用脚手架时同时安装核心技能。将 [工程约定](rules/AGENTS.md) 的正文合并到目标工程根目录已有的 `AGENTS.md`。DeepSeek Harness 若已有同名技能放在 `.dsh/skills/`，同步更新该优先目录中的版本。自定义配置需启用文件系统技能发现和工程说明加载。 [Codex 技能装载](https://developers.openai.com/api/reference/cli) · [Codex 工程说明](https://learn.chatgpt.com/docs/agent-configuration/agents-md) · [DeepSeek 技能发现](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/skill/skill-filesystem/README.md) · [DeepSeek 工程说明](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.md)

在这些宿主中，交付时按 [RTL Skill](skills/fpga-rtl-rules/SKILL.md) 的命令行步骤运行同一 `core` 检查。Antigravity 自动钩子属于该宿主的生命周期集成。

## 模块生成

以下示例从插件根目录执行。

```powershell
python .\skills\fpga-module-scaffold\scripts\scaffold_module.py --subsystem "C:\Work\demo" --name pulse_counter --clock i_clk=8
```

模块标记与四个目录跟随模块版本。规格位于 `spec/`，验证和综合运行各自保留证据。已有项目优先使用自己的清单、约束和仿真库。

[Antigravity 插件格式](https://antigravity.google/docs/build-plugins/) · [生命周期钩子](https://antigravity.google/docs/hooks/)
