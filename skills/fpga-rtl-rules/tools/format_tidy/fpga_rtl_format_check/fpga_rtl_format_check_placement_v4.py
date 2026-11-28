# -*- coding: utf-8 -*-
"""用途：检查 V4 段框骨架，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import aliases


RULE_ID = "V4"
TITLE = "段框骨架"
CATEGORY = "placement"
COVERAGE = "partial"
COMPLETE_UNIT = True
ALIASES = ("N1", "N3", "N6",)


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from aliases(source, "N1", "N3", "N6")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
