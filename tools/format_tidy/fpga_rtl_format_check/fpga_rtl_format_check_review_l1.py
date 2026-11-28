# -*- coding: utf-8 -*-
"""用途：检查 L1 长注释块，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import run


RULE_ID = "L1"
TITLE = "长注释块"
CATEGORY = "review"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    run = []
    for i in range(len(source.lines)+1):
        if i<len(source.lines) and re.match(r"\s*// \S",source.lines[i]) and not source.lines[i].rstrip().endswith("//"):
            run.append(i)
        else:
            if len(run)>=6:
                yield source.line(run[0],f"连续普通说明 {len(run)} 行，供复核。","info",None)
            run=[]


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
