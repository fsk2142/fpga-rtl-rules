# -*- coding: utf-8 -*-
"""用途：检查 S2 注释形态专项，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import aliases


RULE_ID = "S2"
TITLE = "注释形态专项"
CATEGORY = "layout"
COVERAGE = "partial"
ALIASES = ("V5", "V6",)


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from aliases(source, "V5", "V6")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
