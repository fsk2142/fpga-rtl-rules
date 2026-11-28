# -*- coding: utf-8 -*-
"""将清楚可辨的旧中文模块说明头部迁移到 R03。"""

import re

from fpga_rtl_format_check_placement_r03 import LEGACY_BORDER, legacy_description
from fpga_rtl_format_common.layout import HEADER, field_lines, file_header_frame, prologue, standalone_comments
from fpga_rtl_format_cleanup_common import Source, apply_edits


RULE_ID = "R03"
TITLE = "迁移可识别的旧中文模块说明分隔线"
CATEGORY = "placement"
EXPLICIT_ONLY = True


def fix(raw, ext=".sv"):
    source = Source(raw, ext)
    if source.encoding_error is not None or not source.eligible or source.fragment:
        return raw
    prologue_lines = prologue(source)
    if [name for _, name, _ in prologue_lines] != ["resetall", "timescale", "default_nettype"]:
        return raw
    first = prologue_lines[0][0]
    fields = field_lines(source)
    start, end = file_header_frame(source, fields)
    if (tuple(name for _, name, _ in fields) != HEADER or start is None or end is None
            or any(source.lines[i].rstrip("\r\n") != LEGACY_BORDER for i in (start, end))):
        return raw
    comments = {row for row, _, _ in standalone_comments(source)}
    description = legacy_description(source, end, first, comments)
    newline = re.search(r"(?:\r\n|\n|\r)$", source.lines[end])
    if description is None or newline is None:
        return raw
    begin, separator = description
    text = newline[0] + source.text[source.starts[begin]:source.starts[separator]]
    return apply_edits(source, [(source.starts[end + 1], source.starts[first], text)])
