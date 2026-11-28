# -*- coding: utf-8 -*-
"""用途：按 V25 判定合并有明确边界的普通正文。"""

from fpga_rtl_format_check_layout_v25 import paragraphs
from fpga_rtl_format_cleanup_common import Source, apply_edits


RULE_ID = "V25"
TITLE = "提前折行的注释块接成一行"
CATEGORY = "layout"


def fix(raw, ext=".sv"):
    source = Source(raw, ext)
    return apply_edits(source, [(start, end, replacement)
                               for _, start, end, replacement, _, _ in paragraphs(source)])

