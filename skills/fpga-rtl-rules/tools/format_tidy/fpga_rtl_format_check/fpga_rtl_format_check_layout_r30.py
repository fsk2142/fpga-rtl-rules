# -*- coding: utf-8 -*-
"""用途：检查 R30 数字字面量的基数字母与分组，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "R30"
TITLE = "数字字面量的基数字母与分组"
CATEGORY = "layout"
COVERAGE = "direct"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from source.find(r"\b\d+'[sS]?([BODH])(?=[0-9a-fA-FxXzZ?_])", "整数字面量的基数字母应小写。",group=1)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
