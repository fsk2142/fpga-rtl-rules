# -*- coding: utf-8 -*-
"""用途：检查 R44 SystemVerilog 转换表达式，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "R44"
TITLE = "SystemVerilog 转换表达式"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    if source.sv:
        yield from source.find(r"\b(?:\d+|\w+)(?:[ \t]+'[ \t]*\(|'[ \t]+\()","转换目标、单引号和开括号应相邻。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
