# -*- coding: utf-8 -*-
"""用途：检查 R49 独立语句逐行书写，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "R49"
TITLE = "独立语句逐行书写"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from source.find(r"^\s*(?:assign\s+)?\w+\s*(?:<=|=)[^;\r\n]+;[ \t]+(?:assign\s+)?\w+\s*(?:<=|=)[^;\r\n]+;","同级独立赋值应各自起行。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
