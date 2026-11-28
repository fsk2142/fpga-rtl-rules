---
name: fpga-module-scaffold
description: "用于新建独立 FPGA IP 模块、初始化 .fpga-workbench.json 与 rtl/spec/synth/verif 四分目录、登记子系统 README，支持单时钟和多时钟。"
---

# 新建 FPGA IP 模块

从需求确认子系统根目录、新模块名、时钟输入端口和周期（ns）。每个时钟都需要实际周期。器件已知时提供 Vivado 器件串，待定时在综合运行前提供。脚手架使用通用使能寄存器作为可运行示例，各域独立使用同步低有效复位。实现目标模块前，按实际接口、复位和行为修改 RTL、约束、双 TB 和规格。

```powershell
python -X utf8 -B "<skill>/scripts/scaffold_module.py" --subsystem "<subsystem>" --name sample_ip --clock i_clk=8 --clock i_aux_clk=12.5 --part xc7a100tfgg484-2
```

单时钟模块使用一个 `--clock`。模块名采用小写下划线形式，时钟输入端口以 `i_` 开头。生成器复用 [RTL 模板](../fpga-rtl-rules/assets/templates/rtl_register_template.sv)并使用本技能的 [工程模板](assets/templates/)。目标为尚不存在的子目录。子系统 `README.md` 中的自动维护清单为每个模块登记一次规格链接，采用 UTF-8。

## 验收

1. 核对 `.fpga-workbench.json` 的 `kind` 为 `module`，`spec` 指向 `spec/spec.md`。检查 `rtl/`、`spec/`、`synth/`、`verif/` 和 README 登记。
2. 依照 [fpga-rtl-rules](../fpga-rtl-rules/SKILL.md) 对新增自有 RTL 执行只读 `core` 检查。
3. 依照 [fpga-verif-flow](../fpga-verif-flow/SKILL.md) 核对双 TB、文件清单和预期行为，再执行 `verif/run_all.ps1`。
4. 依照 [fpga-synth-audit](../fpga-synth-audit/SKILL.md) 核对器件、约束和时钟关系，再执行 `synth/run_synth.tcl`。多时钟模块提供 `synth/report_cdc.tcl`。跨域路径和时序例外需依据工程事实设计并审核。
5. 按实际日志及报告更新 `verif/verif.md`、`synth/synth.md` 和 `spec/lint.md`。脚手架中的执行状态初值为“未运行”。
