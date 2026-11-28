# -*- coding: utf-8 -*-
"""用途：检查 R24 边沿事件控制的写法，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "R24"
TITLE = "边沿事件控制的写法"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for m in re.finditer(r"\balways(?:_ff)?[ \t]+@([ \t]*)\(([ \t]*)(?:pos|neg)edge\b[^\r\n()]*?([ \t]*)\)",source.code):
        if m[1] or m[2]!=" " or m[3]!=" ":
            yield Finding(*m.span(),"单行边沿事件应采用 @( posedge clk ) 形式。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
