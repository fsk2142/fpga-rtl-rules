# -*- coding: utf-8 -*-
"""用途：机械修正同一行属性声明的字段列位。"""

from fpga_rtl_format_check_layout_r06 import attributed_fields
from fpga_rtl_format_cleanup_common import Source, apply_edits


RULE_ID = "R06"
TITLE = "属性声明字段对齐"
CATEGORY = "layout"


def fix(raw, ext=".sv"):
    source = Source(raw, ext)
    edits = []
    for row, line in enumerate(source.code_lines):
        fields = attributed_fields(line)
        if not fields:
            continue
        base = source.starts[row]
        if any(source.lines[row][left:start].strip(" \t") for _, left, start, _, _ in fields):
            continue
        previous_end = len(line[:fields[0][1]].expandtabs(4))
        for _, left, start, end, expected in fields:
            edits.append((base + left, base + start, " " * (expected - previous_end)))
            previous_end = expected + len(line[start:end].expandtabs(4))
    return apply_edits(source, edits)
