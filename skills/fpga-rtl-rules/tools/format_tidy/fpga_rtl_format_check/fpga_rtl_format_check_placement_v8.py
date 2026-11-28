# -*- coding: utf-8 -*-
"""用途：检查 V8 块内注释，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import run


RULE_ID = "V8"
TITLE = "块内注释"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    inside=False
    for i,line in enumerate(source.code_lines):
        if re.match(r"\s*always(?:_ff|_comb|_latch)?\b",line):
            inside=True
        if inside and re.match(r"\s*//\s+\S",source.lines[i]) and i and source.code_lines[i-1].strip().endswith(";"):
            yield source.line(i,"过程内说明需确认是否绑定到具体分支或表项。","review",None)
        if inside and re.fullmatch(r"\s*end\s*",line):
            inside=False


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
