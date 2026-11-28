# -*- coding: utf-8 -*-
"""用途：检查 R11 文件头内容，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import field_lines


RULE_ID = "R11"
TITLE = "文件头内容"
CATEGORY = "review"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    for i, name, value in field_lines(source):
        if name == "File Name" and source.filename and value != source.filename:
            yield source.line(i, f"文件头文件名应为 {source.filename}。")
        if name == "Module Name" and source.units and value != source.units[0][1]:
            yield source.line(i, f"文件头主单元名应为 {source.units[0][1]}。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
