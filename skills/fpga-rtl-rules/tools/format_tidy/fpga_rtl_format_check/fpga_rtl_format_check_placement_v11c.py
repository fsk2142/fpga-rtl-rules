# -*- coding: utf-8 -*-
"""用途：检查 V11c 连续赋值组，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import group_check


RULE_ID = "V11c"
TITLE = "连续赋值组"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from group_check(source,r"assign\b","连续赋值组")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
