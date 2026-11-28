# -*- coding: utf-8 -*-
"""用途：检查 V7 行尾注释，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "V7"
TITLE = "行尾注释"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for match in source.comments:
        line = source.point(match.start())["line"]-1
        prefix = source.code[source.starts[line]:match.start()]
        if match[0].startswith("//") and prefix.strip() and not re.match(r"//\s*(?:synopsys|synthesis|verilator|pragma)\b", match[0], re.I):
            yield Finding(*match.span(), "普通说明应放到所属代码的上方。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
