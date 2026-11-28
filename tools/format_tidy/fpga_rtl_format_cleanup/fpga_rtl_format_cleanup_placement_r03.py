# -*- coding: utf-8 -*-
"""将清楚可辨的文件头间隔迁移到 R03。"""

import re

from fpga_rtl_format_check_placement_r03 import BORDER, DESCRIPTION_SEPARATOR, module_description
from fpga_rtl_format_common.layout import HEADER, field_lines, file_header_frame, prologue
from fpga_rtl_format_cleanup_common import Source, apply_edits


RULE_ID = "R03"
TITLE = "整理可识别的中文模块说明结束线和文件首间隔"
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
    if (tuple(name for _, name, _ in fields) != HEADER or start is None or end is None or end >= first
            or any(source.lines[i].rstrip("\r\n") != BORDER for i in (start, end))):
        return raw
    description = module_description(source, end, first)
    text = ""
    if description:
        begin, last, separator = description
        newline = re.search(r"(?:\r\n|\n|\r)$", source.lines[separator if separator is not None else last])
        if newline is None:
            return raw
        text = source.text[source.starts[begin]:source.starts[last + 1]] + BORDER + newline[0]
    else:
        between = source.text[source.starts[end + 1]:source.starts[first]].strip()
        if between and not DESCRIPTION_SEPARATOR.fullmatch(between):
            return raw
    return apply_edits(source, [(source.starts[end + 1], source.starts[first], text)])
