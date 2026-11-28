# -*- coding: utf-8 -*-
"""用途：检查 R48 声明中的多维范围排列，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "R48"
TITLE = "声明中的多维范围排列"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for m in re.finditer(r"^[ \t]*(?:input|output|inout|logic|wire|reg|parameter|localparam)\b[^\r\n;=]*(?P<gap>\][ \t]+\[)",source.code,re.M):
        yield Finding(*m.span("gap"),"同组连续声明维度之间不留空格。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
