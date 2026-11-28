# -*- coding: utf-8 -*-
"""用途：检查 R39 尾缀的位置与含义，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import pending


RULE_ID = "R39"
TITLE = "尾缀的位置与含义"
CATEGORY = "naming"
COVERAGE = "candidate"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from pending(source,r"\b\w+_(?:n|vld|cnt|err|r|d|meta|sync)\b","需根据真实位宽、极性、用途和流水关系核对尾缀。", advisory=True)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
