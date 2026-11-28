# -*- coding: utf-8 -*-
"""用途：检查 R53 多行模块声明表逐项起行，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import read_list


RULE_ID = "R53"
TITLE = "多行模块声明表逐项起行"
CATEGORY = "layout"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    for unit in source.units:
        if not re.match(r"\s*module\b", unit[0]):
            continue
        entry = re.match(r"\s*(#\s*)?\(", source.code[unit.end():])
        if not entry:
            continue
        opening = unit.end() + entry.end() - 1
        for _ in range(2 if entry[1] else 1):
            closing, items = read_list(source.code, opening)
            if closing is None:
                yield source.uncertain("声明表括号无法配对。", opening)
                break
            if source.point(opening)["line"] != source.point(closing)["line"]:
                seen = set()
                for start, end in items:
                    item = re.match(r"\s*(?:(?:input|output|inout|parameter|localparam)\b|\w+)", source.code[start:end])
                    if not item:
                        continue
                    offset = start + len(item[0]) - len(item[0].lstrip())
                    line = source.point(offset)["line"]
                    if line in seen:
                        yield Finding(offset, end, "多行声明表每个顶层项单独起行。")
                    seen.add(line)
            next_open = re.match(r"\s*\(", source.code[closing + 1:])
            if not next_open:
                break
            opening = closing + next_open.end()


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
