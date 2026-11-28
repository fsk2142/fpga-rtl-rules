# -*- coding: utf-8 -*-
"""用途：检查 R54 区分位宽、容量、上限与末索引，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import pending


RULE_ID = "R54"
TITLE = "区分位宽、容量、上限与末索引"
CATEGORY = "naming"
COVERAGE = "candidate"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from pending(source,r"\b\w+_(?:W|DEPTH|MAX|LAST|BYTES|CYCLES)\b","名称单位和边界角色需结合声明及使用点确认。", advisory=True)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
