# -*- coding: utf-8 -*-
"""用途：检查 S1 块前副标题专项，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import aliases


RULE_ID = "S1"
TITLE = "块前副标题专项"
CATEGORY = "placement"
COVERAGE = "partial"
ALIASES = ("V10",)


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from aliases(source, "V10")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
