---
name: fpga-verif-flow
description: >-
  编写、调试或运行 FSK FPGA 模块的 QuestaSim 功能与覆盖率 testbench，维护 run.do、run_all.ps1、verif.md 和检查摘要。
---

# FPGA 模块验证

从模块标记读取规格路径，先确认接口、时钟域、复位、参数和本次改动的验收场景。检查既有脚本、显式编译顺序、include 路径、厂商仿真库和仿真顶层。若只需编写测试，交付对应测试和复现命令。

## 功能、覆盖与专项用例

- `tb_<module>.sv` 验证主功能、协议边界、复位和失败路径。每项使用可观测的预期值，失败发出明确的错误与退出状态。
- `tb_<module>_cov.sv` 验证场景命中，按项目实际机制记录 covergroup、断言或显式功能计数。功能覆盖与 UCDB 的结构覆盖分别报告。
- `<module>_tb_common.svh` 共享模型、采样与断言辅助代码。保留各顶层的独立启动、日志和退出状态。专项 `*_probe.sv` 只随对应复现用例运行。
- `run.do` 显式选择设计源、顶层与结果。compile、elaboration、运行和判定都须有效。Questa 命令或日志中的失败应传播到 `run_all.ps1`。已有项目保留实际参数和编译清单。

在模块根目录可用 PowerShell 7 调用脚手架的 `pwsh -NoProfile -File verif/run_all.ps1`。用 `-Only tb_<module>` 或 `-Only tb_<module>_cov` 单跑。先确认实际 `vsim` 路径和许可。用户授权运行时，捕获这次命令的退出码和新生成的日志。将功能、场景覆盖、结构覆盖和未运行项分别写入 `verif/verif.md`，更新 `spec/lint.md` 第 2 节并链接证据。
