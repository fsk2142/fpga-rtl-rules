# -*- coding: utf-8 -*-
"""用途：检查 R03 文件首间隔，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import field_lines, file_header_frame, prologue, standalone_comments


RULE_ID = "R03"
TITLE = "文件首间隔"
CATEGORY = "placement"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    rows = prologue(source)
    if not rows:
        return
    first = rows[0][0]
    if first and not source.lines[first-1].strip():
        yield source.line(first-1, "模块说明末行或无说明时的头框须紧接首条指令。")
    start, end = file_header_frame(source, field_lines(source))
    if start is not None and end is not None and end < first:
        body = [i for i in range(end + 1, first) if source.lines[i].strip()]
        comments = {row for row, _, _ in standalone_comments(source)}
        if body and all(i in comments for i in body) and body[0] != end + 2:
            yield source.line(body[0], "文件头末框线与模块说明之间须留一个空行。")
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
