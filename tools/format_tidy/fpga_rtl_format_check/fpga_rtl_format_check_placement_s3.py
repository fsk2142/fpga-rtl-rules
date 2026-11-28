# -*- coding: utf-8 -*-
"""用途：检查 S3 端口组首注释，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import aliases


RULE_ID = "S3"
TITLE = "端口组首注释"
CATEGORY = "placement"
COVERAGE = "partial"
ALIASES = ("V11e",)


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from aliases(source,"V11e")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
