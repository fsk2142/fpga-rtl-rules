# -*- coding: utf-8 -*-
"""用途：检查 R03 文件首间隔，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import HEADER, field_lines, file_header_frame, prologue, standalone_comments


RULE_ID = "R03"
TITLE = "文件首间隔"
CATEGORY = "placement"
COVERAGE = "partial"
COMPLETE_UNIT = True

LEGACY_BORDER = "//" + "=" * 82 + "//"
TOOL_COMMENT = re.compile(r"^//\s*(?:pragma\b|synthesis\b|synopsys\b|verilator\b|cadence\b|"
                          r"translate_(?:on|off)\b|fmt\s*:)", re.I)


def legacy_description(source, header_end, first, comments):
    """识别旧头部里紧邻首指令的独立说明分隔线。"""
    separator = first - 1
    if separator <= header_end + 1 or source.lines[separator].rstrip("\r\n") != LEGACY_BORDER:
        return None
    start = next((i for i in range(header_end + 1, separator) if source.lines[i].strip()), separator)
    if start >= separator:
        return None
    rows = [i for i in range(start, separator) if source.lines[i].strip()]
    if (rows[-1] != separator - 1 or any(i not in comments for i in rows)
            or any(source.lines[i].startswith("//====") or TOOL_COMMENT.match(source.lines[i].lstrip())
                   for i in rows)
            or not re.search(r"[\u3400-\u9fff]", "".join(source.lines[start:separator]))):
        return None
    return start, separator


def check(source):
    """读取共享源码视图并逐条报告。"""
    rows = prologue(source)
    if not rows:
        return
    first = rows[0][0]
    if first and not source.lines[first-1].strip():
        yield source.line(first-1, "模块说明末行或无说明时的头框须紧接首条指令。")
    fields = field_lines(source)
    start, end = file_header_frame(source, fields)
    if start is not None and end is not None and end < first:
        body = [i for i in range(end + 1, first) if source.lines[i].strip()]
        comments = {row for row, _, _ in standalone_comments(source)}
        if body and all(i in comments for i in body) and body[0] != end + 2:
            yield source.line(body[0], "文件头末框线与模块说明之间须留一个空行。")
        elif tuple(name for _, name, _ in fields) == HEADER and legacy_description(source, end, first, comments):
            yield source.line(first - 1, "旧模块说明分隔线妨碍说明末行紧接首条指令。")
    for a, b in zip(rows, rows[1:]):
        if a[1] in {"resetall", "timescale"} and b[1] in {"timescale", "default_nettype"} and b[0]-a[0]>1:
            if all(not row.strip() for row in source.lines[a[0]+1:b[0]]):
                yield source.line(a[0]+1, "相邻文件首指令之间不留空行。")
    last = rows[-1][0]
    if source.units:
        entry = source.point(source.units[0].start(1))["line"]-1
        gap = source.lines[last+1:entry]
        if all(not row.strip() for row in gap) and len(gap) != 1:
            yield source.line(entry, "最后一条文件首指令到编译单元应留一个空行。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
