# -*- coding: utf-8 -*-
"""用途：检查 R12 前缀与简写，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import pending


RULE_ID = "R12"
TITLE = "前缀与简写"
CATEGORY = "naming"
COVERAGE = "candidate"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from pending(source,r"\b(?:(?:i|o)_)?[wr]_[A-Za-z]\w*","短前缀需结合读写角色核对是否采用 wr_ 或 rd_。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
