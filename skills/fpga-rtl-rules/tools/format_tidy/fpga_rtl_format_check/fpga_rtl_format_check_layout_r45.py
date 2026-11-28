# -*- coding: utf-8 -*-
"""用途：检查 R45 拼接和复制表达式的外形，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "R45"
TITLE = "拼接和复制表达式的外形"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from source.find(r"(?<=\=)[ \t]*\{[ \t]+[^{}\r\n;]+(?:,[^{}\r\n;]+)\}","普通行内拼接左花括号后不留填充空格。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
