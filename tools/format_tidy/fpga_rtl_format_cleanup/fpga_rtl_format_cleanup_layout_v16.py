# -*- coding: utf-8 -*-
"""用途：按 V16 检查器确认的区间处理 Tab 和行尾空白。"""

from fpga_rtl_format_check_layout_v16 import check
from fpga_rtl_format_check_layout_v25 import display_width
from fpga_rtl_format_cleanup_common import Source, apply_edits


RULE_ID = "V16"
TITLE = "Tab 换 4 空格 + 删行尾空白"
CATEGORY = "layout"


def fix(raw, ext=".sv"):
    source = Source(raw, ext)
    edits = []
    for item in check(source):
        if item.level != "serious":
            continue
        replacement = ""
        if source.text[item.start:item.end] == "\t" and item.reason.startswith("普通排版"):
            start = source.starts[source.point(item.start)["line"] - 1]
            replacement = " " * (4 - display_width(source.text[start:item.start]) % 4)
        edits.append((item.start, item.end, replacement))
    return apply_edits(source, edits)

