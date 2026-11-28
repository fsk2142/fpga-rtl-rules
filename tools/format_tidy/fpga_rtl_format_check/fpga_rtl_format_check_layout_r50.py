# -*- coding: utf-8 -*-
"""用途：检查 R50 独立 property 声明的布局，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "R50"
TITLE = "独立 property 声明的布局"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    if source.sv:
        yield from source.find(r"^[ \t]*property[ \t]+\w+(?:[ \t]*\([^;\r\n]*\))?;[ \t]*\S","独立 property 的主体应另起一行。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
