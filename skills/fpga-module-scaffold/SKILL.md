---
name: fpga-module-scaffold
description: "新建 FPGA 模块、搭 IP 骨架或生成寄存器、状态机 FSM、AXI-Stream 模板时使用。初始化模块标记和 rtl/spec/synth/verif 目录。"
---

# 新建 FPGA IP 模块

从需求确认子系统根目录、新模块名、时钟输入端口和周期（ns）。每个时钟都需要实际周期。器件已知时提供 Vivado 器件串，待定时在综合运行前提供。选择 `register`、`fsm` 或 `axis`，按实际接口、复位和行为调整生成的 RTL、约束、双 TB 和规格。

```powershell
python -B "<rtl-skill>/scripts/fsk_wb.py" new --subsystem "<subsystem>" --name sample_ip --clock i_clk=8 --template axis
```

默认 `register` 可重复传入 `--clock`，`fsm` 和 `axis` 使用单时钟。模块名采用小写下划线形式，时钟输入端口以 `i_` 开头。用 `new --help` 查看选项。分开放置两个技能时，可直接调用本技能的 `scripts/scaffold_module.py`，并用 `--rtl-rules-dir` 指定 RTL Skill。目标为尚不存在的子目录。子系统 `README.md` 的模块清单以 UTF-8 登记规格链接。

## 验收

1. 核对 `.fpga-workbench.json` 的 `kind` 为 `module`，`spec` 指向 `spec/spec.md`。检查 `rtl/`、`spec/`、`synth/`、`verif/` 和 README 登记。
2. 依照 [fpga-rtl-rules](../fpga-rtl-rules/SKILL.md) 对新增自有 RTL 执行只读 `core` 检查。
3. 依照 [fpga-verif-flow](../fpga-verif-flow/SKILL.md) 核对双 TB、文件清单和预期行为，再执行 `verif/run_all.ps1`。
4. 依照 [fpga-synth-audit](../fpga-synth-audit/SKILL.md) 核对器件、约束和时钟关系，再执行 `synth/run_synth.tcl`。多时钟模块提供 `synth/report_cdc.tcl`。跨域路径和时序例外需依据工程事实设计并审核。
5. 按实际日志及报告更新 `verif/verif.md`、`synth/synth.md` 和 `spec/lint.md`。脚手架中的执行状态初值为“未运行”。
