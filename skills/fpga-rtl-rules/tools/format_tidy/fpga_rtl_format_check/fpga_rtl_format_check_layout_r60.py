# -*- coding: utf-8 -*-
"""用途：检查 R60 普通调用名称与括号相邻，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "R60"
TITLE = "普通调用名称与括号相邻"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for m in re.finditer(r"(\$(?:clog2|signed|unsigned|isunknown|onehot0?|stable|rose|fell))[ \t]+(?=\()",source.code):
        yield Finding(m.end(1),m.end(),"系统函数调用名与开括号应相邻。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
