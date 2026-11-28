# -*- coding: utf-8 -*-
"""用途：折叠 V15 确认超宽且有安全断点的独立注释。"""

from fpga_rtl_format_check_layout_v15 import CODE_LIMIT, PARAMETER_RHS_COLUMN, comment_width_findings, parameter_fold
from fpga_rtl_format_cleanup_common import Source, apply_edits


RULE_ID = "V15"
TITLE = "折行超宽的独立注释与参数"
CATEGORY = "layout"


def fix(raw, ext=".sv"):
    source = Source(raw, ext)
    edits = []
    for _, start, end, folded in comment_width_findings(source):
        if folded:
            row = source.point(start)["line"] - 1
            original = source.lines[row]
            eol = original[len(original.rstrip("\r\n")):] or "\n"
            edits.append((start, end, eol.join(folded)))
    for row, original in enumerate(source.lines):
        raw_line = original.rstrip("\r\n")
        if len(raw_line.rstrip(" \t").expandtabs(4)) <= CODE_LIMIT:
            continue
        if gap := parameter_fold(source.code_lines[row].rstrip("\r\n"), raw_line):
            base = source.starts[row]
            eol = original[len(raw_line):] or "\n"
            edits.append((base+gap[0], base+gap[1], eol+" "*PARAMETER_RHS_COLUMN))
    return apply_edits(source, edits)
