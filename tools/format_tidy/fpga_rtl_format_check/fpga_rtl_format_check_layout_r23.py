# -*- coding: utf-8 -*-
"""用途：检查 R23 控制关键字与条件括号，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "R23"
TITLE = "控制关键字与条件括号"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for match in re.finditer(r"\b(?:if|case[xz]?|for|while|repeat)([ \t]*)\(",source.code):
        if match[1]!=" ":
            yield Finding(*match.span(1),"控制关键字与开括号之间应留一个空格。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
