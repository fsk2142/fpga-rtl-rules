# -*- coding: utf-8 -*-
"""用途：检查 V14 断言保护写法，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import directives


RULE_ID = "V14"
TITLE = "断言保护写法"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    guard=[]
    by_row={i:(name,val) for i,name,val in directives(source)}
    for i,line in enumerate(source.code_lines):
        name,val=by_row.get(i,("", ""))
        if name in {"ifdef","ifndef"}:
            guard.append([name=="ifndef" and val=="SYNTHESIS",True])
        elif name in {"else","elsif"} and guard:
            guard[-1][1]=False
        elif name=="endif" and guard:
            guard.pop()
        elif re.match(r"\s*(?:\w+\s*:\s*)?assert\s*(?:property\b|\()",line) and not any(a and b for a,b in guard):
            yield source.line(i,"该断言未位于已确认的 ifndef SYNTHESIS 分支。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
