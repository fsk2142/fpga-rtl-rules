# -*- coding: utf-8 -*-
"""用途：检查 R46 声明属性的留白与附着，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "R46"
TITLE = "声明属性的留白与附着"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for m in re.finditer(r"\(\*([ \t]*)(?:ASYNC_REG|ram_style|mark_debug)\b[^\r\n]*?([ \t]*)\*\)",source.text):
        if any(x.start()<=m.start()<x.end() for x in source.regions):
            continue
        if m[1]!=" " or m[2]!=" ":
            yield Finding(*m.span(),"声明属性两端内侧各留一空格。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
