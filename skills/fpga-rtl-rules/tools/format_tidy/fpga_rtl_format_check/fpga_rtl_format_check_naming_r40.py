# -*- coding: utf-8 -*-
"""用途：检查 R40 按对象类型采用稳定的名字外形，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "R40"
TITLE = "按对象类型采用稳定的名字外形"
CATEGORY = "naming"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for m in re.finditer(r"^[ \t]*(?:parameter|localparam)\s+(?:int|integer)\s+(?:unsigned\s+|signed\s+)?(\w+)\s*=",source.code,re.M):
        if not re.fullmatch(r"[A-Z][A-Z0-9_]*",m[1]):
            yield Finding(*m.span(1),"参数名字外形需核对是否启用了全大写约定。","review",None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
