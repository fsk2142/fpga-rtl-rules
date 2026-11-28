# -*- coding: utf-8 -*-
"""用途：检查 R15 过程块关键字，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "R15"
TITLE = "过程块关键字"
CATEGORY = "construct"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    if source.sv:
        yield from source.find(r"\balways[ \t]+@[ \t]*(?:\*[ \t]*|\([ \t]*\*[ \t]*\))","SV 组合过程应采用 always_comb。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
