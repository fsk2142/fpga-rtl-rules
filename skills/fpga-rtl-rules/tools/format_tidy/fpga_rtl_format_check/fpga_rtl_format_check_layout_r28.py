# -*- coding: utf-8 -*-
"""用途：检查 R28 定宽范围与索引位选的间隔，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "R28"
TITLE = "定宽范围与索引位选的间隔"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from source.find(r"\[[ \t]*[\w+-]+(?:[ \t]+:[ \t]*|:[ \t]+)\w+[ \t]*\]","简单范围冒号两侧不留空格。")
    for m in re.finditer(r"\[[^\]\r\n]*?([ \t]*)([+-]:)([ \t]*)[^\]\r\n]*\]",source.code):
        if m[1]!=" " or m[3]!=" ":
            yield Finding(*m.span(2),"索引位选运算符两侧各留一空格。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
