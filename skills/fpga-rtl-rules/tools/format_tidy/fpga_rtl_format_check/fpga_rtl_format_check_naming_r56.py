# -*- coding: utf-8 -*-
"""用途：检查 R56 多时钟模块用域词区分时钟和复位，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import pending


RULE_ID = "R56"
TITLE = "多时钟模块用域词区分时钟和复位"
CATEGORY = "naming"
COVERAGE = "candidate"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from pending(source,r"\b(?:input|output)\b[^\r\n]*\b(?:clk|rst|reset)\w*\b","需解析实际时钟域和协议角色后判断域限定词。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
