# -*- coding: utf-8 -*-
"""用途：检查 R43 成员和作用域限定写作连续路径，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "R43"
TITLE = "成员和作用域限定写作连续路径"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from source.find(r"\b[A-Za-z_]\w*(?:[ \t]+\.[ \t]*|[ \t]*\.[ \t]+|[ \t]+::[ \t]*|[ \t]*::[ \t]+)[A-Za-z_]\w*","已识别的普通成员路径或限定名中的选择符应与相邻名字连续。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
