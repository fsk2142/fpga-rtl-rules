# -*- coding: utf-8 -*-
"""用途：检查 R34 case 项标签与分隔冒号，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "R34"
TITLE = "case 项标签与分隔冒号"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for m in re.finditer(r"^[ \t]*(default|(?:ST|S)_[A-Z0-9_]+)([ \t]*):([ \t]*)(?=\S)",source.code,re.M):
        if not m[2] or m[3]!=" ":
            yield Finding(*m.span(),"已识别 case 标签的冒号前须留空，同行正文前留一个空格。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
