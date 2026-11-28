# -*- coding: utf-8 -*-
"""用途：检查 V1 文件头，输出可定位的源码诊断。"""

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import HEADER, field_lines, file_header_frame
from fpga_rtl_format_check_layout_v25 import display_width


RULE_ID = "V1"
TITLE = "文件头"
CATEGORY = "layout"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    rows = field_lines(source)
    if [name for _, name, _ in rows] != list(HEADER):
        yield Finding(0, 0, "文件头八项元数据有缺失、重复或顺序不符。")
    start, end = file_header_frame(source, rows)
    if start is None or end is None:
        yield Finding(0, 0, "文件头八字段须置于同一对框线内。")
        return
    expected = "//" + "=" * 82 + "//"
    for row in (start, end):
        if source.lines[row].rstrip("\r\n") != expected:
            yield source.line(row, "文件头边线应为 86 列，含 82 个等号。")
    for row in range(start + 1, end):
        line = source.lines[row].rstrip("\r\n")
        if display_width(line) != 86 or not (line.startswith("//") and line.endswith("//")):
            yield source.line(row, "文件头内容行应为 86 显示列并与框线对齐。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
