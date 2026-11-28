# -*- coding: utf-8 -*-
"""用途：检查 V23 if 分支带块，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "V23"
TITLE = "if 分支带块"
CATEGORY = "construct"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for m in re.finditer(r"^[ \t]*(?:end[ \t]+)?(?:else[ \t]+)?if[ \t]*\([^()\r\n]*\)[ \t]*(?:\r?\n[ \t]*)?(\w+[ \t]*(?:<=|=(?!=)))",source.code,re.M):
        yield Finding(*m.span(1),"该 if 分支的直接赋值缺少 begin/end。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
