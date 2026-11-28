# -*- coding: utf-8 -*-
"""用途：检查 R05 四空格缩进，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import indentation


RULE_ID = "R05"
TITLE = "四空格缩进"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from indentation(source)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
