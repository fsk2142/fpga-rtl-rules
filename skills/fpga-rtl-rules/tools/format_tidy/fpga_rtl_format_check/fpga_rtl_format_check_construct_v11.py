# -*- coding: utf-8 -*-
"""用途：检查 V11 单声明，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "V11"
TITLE = "单声明"
CATEGORY = "construct"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for m in re.finditer(r"^[ \t]*(?:logic|wire|reg|bit)\s+(?:\[[^\]\r\n]+\]\s*)?\w+\s*,\s*(\w+)\s*;",source.code,re.M):
        if m.start()>0 and source.units:
            yield Finding(*m.span(1),"该普通声明包含多个标识符，需确认是否属模块级声明。","review",None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
