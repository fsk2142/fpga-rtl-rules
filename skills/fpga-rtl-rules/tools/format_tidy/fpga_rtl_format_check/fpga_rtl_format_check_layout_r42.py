# -*- coding: utf-8 -*-
"""用途：检查 R42 表达式运算符留白，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "R42"
TITLE = "表达式运算符留白"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from source.find(r"(?<=\w)(?:&&|\|\||===?|!=)(?=\w)","同行二元逻辑或比较运算符两侧应留空格。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
