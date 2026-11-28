---
name: fpga-synth-audit
description: >-
  编写、检查或运行 FSK FPGA 模块的 Vivado OOC 综合、XDC 和 CDC 检查，维护 synth.md 及综合检查摘要。
---

# FPGA OOC 综合与 CDC

从真实规格或用户配置取得顶层、目标器件、文件顺序、时钟周期、复位和例化依赖。维护 `synth/run_synth.tcl` 和 `synth/<module>.xdc`。加载实际端口和有效约束。控制域异步分组、false path 和时序例外须能对应协议及同步结构。

- 脚手架从模块根目录运行 `vivado -mode batch -source synth/run_synth.tcl`，未预设器件时加 `-tclargs <part>`。使用用户实际安装版本的 `vivado` 启动脚本。现有工程可能使用工程模式或其它参数，先读取对应入口。
- 多时钟模块核对域边界、相关数据的完整性、同步器、异步复位释放和有效约束。脚手架的 `synth/report_cdc.tcl` 读取实际本轮综合 checkpoint。逐项说明异步路径与未识别结构，以及已有豁免的依据。
- 用户授权执行时，收集新生成的日志、`utilization.rpt`、`timing_summary.rpt` 和适用的 CDC 报告。按阶段记录资源、时序、关键警告及未约束路径。仅完成 OOC 综合时，结果写为综合后数据。
- 更新 `synth/synth.md` 的器件、命令、报告与限制。把当期摘要和证据链接写入 `spec/lint.md` 第 3 节，板级实现和上板证据各自独立记录。
