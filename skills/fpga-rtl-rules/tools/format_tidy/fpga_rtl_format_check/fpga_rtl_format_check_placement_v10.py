# -*- coding: utf-8 -*-
"""用途：检查 V10 块前副标题，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import SUBTITLE, blocks, nearest_comments


RULE_ID = "V10"
TITLE = "块前副标题"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for i in blocks(source):
        if not any(SUBTITLE.fullmatch(source.lines[j].strip()) for j in nearest_comments(source,i)):
            yield source.line(i, "实际过程块或子程序缺少相邻副标题。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
