# -*- coding: utf-8 -*-
"""用途：检查 R47 结构体和联合类型的成员表，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import type_declaration_columns


RULE_ID = "R47"
TITLE = "结构体和联合类型的成员表"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    if source.sv:
        yield from type_declaration_columns(source, "struct")
        yield from source.find(r"\b(?:struct|union)\b[^{}\r\n]*\{[^{}\r\n]*;[^{}\r\n]*;[^{}\r\n]*\}","两个完整结构体成员声明应分行。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
