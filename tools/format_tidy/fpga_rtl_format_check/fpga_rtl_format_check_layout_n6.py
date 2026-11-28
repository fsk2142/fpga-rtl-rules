# -*- coding: utf-8 -*-
"""用途：检查 N6 段框形态，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import section_groups


RULE_ID = "N6"
TITLE = "段框形态"
CATEGORY = "layout"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    for _, _, boxes in section_groups(source):
        for line, name in boxes:
            expected = ("//" + "="*82 + "//", ("//    " + name).ljust(84) + "//", "//" + "="*82 + "//")
            for row, value in zip(range(line-1,line+2), expected):
                if source.lines[row].rstrip("\r\n") != value:
                    yield source.line(row, "段框应为 86 列，标题及右侧结束标记须按模板排列。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
