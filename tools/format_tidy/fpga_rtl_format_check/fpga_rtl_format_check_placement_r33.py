# -*- coding: utf-8 -*-
"""用途：检查 R33 同级功能组之间留一空行，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import SUBTITLE, directives, standalone_comments


RULE_ID = "R33"
TITLE = "同级功能组之间留一空行"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """比较相邻且有代码的同级副标题组。"""
    headings = [row for row, text, _ in standalone_comments(source) if SUBTITLE.fullmatch(text)]
    boundaries = sorted({i for row, _ in source.boxes for i in range(row - 1, row + 2)}
                        | {row for row, _, _ in directives(source)})
    for start, middle, stop in zip(headings, headings[1:], [*headings[2:], len(source.lines)]):
        if any(start < row <= middle for row in boundaries):
            continue
        first_indent = len(source.lines[start]) - len(source.lines[start].lstrip(" \t"))
        second_indent = len(source.lines[middle]) - len(source.lines[middle].lstrip(" \t"))
        if first_indent != second_indent:
            continue
        stop = min(next((row for row in boundaries if row > middle), stop), stop)
        if not any(line.strip() and not re.match(r"\s*end(?:module|package|function|task|generate|case)?\b", line)
                   for line in source.code_lines[middle+1:stop]):
            continue
        last = middle - 1
        while last > start and not source.lines[last].strip():
            last -= 1
        if last > start and last != middle - 2 and re.search(r";\s*$|\bend\s*$", source.code_lines[last]):
            yield source.line(middle, "相邻同级功能组之间应留一个空行。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
