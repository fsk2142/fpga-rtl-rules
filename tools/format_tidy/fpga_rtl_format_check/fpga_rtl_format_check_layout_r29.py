# -*- coding: utf-8 -*-
"""用途：检查 R29 枚举成员逐行排列，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import type_declaration_columns


RULE_ID = "R29"
TITLE = "枚举成员逐行排列"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    if source.sv:
        yield from type_declaration_columns(source, "enum")
        yield from source.find(r"\benum\b[^{}\r\n]*\{[^{}\r\n]*,[^{}\r\n]*\}","多个枚举成员应分行排列。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
