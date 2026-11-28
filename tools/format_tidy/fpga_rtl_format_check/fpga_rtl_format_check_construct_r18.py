# -*- coding: utf-8 -*-
"""用途：检查 R18 case 默认项，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "R18"
TITLE = "case 默认项"
CATEGORY = "construct"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for m in re.finditer(r"\bcase[xz]?\b(.*?)\bendcase\b",source.code,re.S):
        if not re.search(r"\bdefault\s*:",m[1]):
            yield Finding(m.start(),m.end(),"未见直接 default 项，需核对选择器及项目例外。","review",None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
