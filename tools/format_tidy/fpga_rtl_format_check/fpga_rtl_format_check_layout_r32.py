# -*- coding: utf-8 -*-
"""用途：检查 R32 并发断言的多行排版，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "R32"
TITLE = "并发断言的多行排版"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from source.find(r"^[ \t]*(?:\w+\s*:\s*)?assert\s+property[^\r\n]*(?:\r?\n[^\r\n]+){1,3}\)[ \t]+else\s+\$\w+","已有多行属性的失败动作应另起一行。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
