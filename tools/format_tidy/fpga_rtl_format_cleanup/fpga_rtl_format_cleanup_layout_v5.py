# -*- coding: utf-8 -*-
"""用途：按检查器识别的副标题区间补齐横线。"""

from fpga_rtl_format_check_layout_v5 import malformed_subtitles
from fpga_rtl_format_cleanup_common import Source, apply_edits


RULE_ID = "V5"
TITLE = "副标题外形"
CATEGORY = "layout"

def fix(raw, ext=".sv"):
    source = Source(raw, ext)
    edits = []
    for _, shape, match in malformed_subtitles(source):
        if not shape["marker"]:
            edits.append((*match.span(), f"//---- {shape['title']} ----"))
    return apply_edits(source, edits)

