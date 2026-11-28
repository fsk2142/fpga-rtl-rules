# -*- coding: utf-8 -*-
"""用途：检查 V3 声明骨架，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "V3"
TITLE = "声明骨架"
CATEGORY = "construct"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from source.find(r"^[ \t]*module[ \t]+\w+[ \t]*#\(", "带参数模块声明使用 # (。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
