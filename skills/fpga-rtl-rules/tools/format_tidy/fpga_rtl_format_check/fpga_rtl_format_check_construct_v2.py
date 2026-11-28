# -*- coding: utf-8 -*-
"""用途：检查 V2 文件首指令，输出可定位的源码诊断。"""

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import prologue


RULE_ID = "V2"
TITLE = "文件首指令"
CATEGORY = "construct"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    expected = [("resetall", ""), ("timescale", "1ns/1ps"), ("default_nettype", "none")]
    actual = [(name, value.replace(" ", "") if name == "timescale" else value) for _, name, value in prologue(source)
              if name in {a for a, _ in expected}]
    if actual != expected:
        yield Finding(0, 0, "文件首应依次为 resetall、timescale 1ns/1ps、default_nettype none。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
