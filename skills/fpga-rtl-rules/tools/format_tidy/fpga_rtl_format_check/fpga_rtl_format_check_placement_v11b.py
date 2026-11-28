# -*- coding: utf-8 -*-
"""用途：检查 V11b 信号声明组，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import group_check


RULE_ID = "V11b"
TITLE = "信号声明组"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from group_check(source,r"(?:logic|wire|reg|bit)\b","信号声明组", module_only=True)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
