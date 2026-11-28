# -*- coding: utf-8 -*-
"""用途：检查 S4 章节声明组，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import aliases, group_check


RULE_ID = "S4"
TITLE = "章节声明组"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    selected = getattr(source, "selected_rules", ())
    yield from aliases(source, *(rule for rule in ("V11b", "V11d") if rule not in selected))
    yield from group_check(source, r"typedef\b", "类型声明组")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
