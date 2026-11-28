# -*- coding: utf-8 -*-
"""用途：按 R63 判定将普通缩进落到四空格网格。"""

from fpga_rtl_format_check_layout_r63 import targets
from fpga_rtl_format_cleanup_common import Source, apply_edits


RULE_ID = "R63"
TITLE = "按四空格网格和最低续行层级整理普通缩进"
CATEGORY = "layout"


def fix(raw, ext=".sv"):
    source = Source(raw, ext)
    edits = [(source.starts[row], source.starts[row] + length, " " * target)
             for row, length, target in targets(source)
             if source.lines[row][length:].strip() and not source.lines[row][length].isspace()]
    return apply_edits(source, edits)

