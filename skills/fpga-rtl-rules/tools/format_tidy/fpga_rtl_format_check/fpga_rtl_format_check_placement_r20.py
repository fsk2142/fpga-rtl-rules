# -*- coding: utf-8 -*-
"""用途：检查 R20 段内功能顺序，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_check_layout_r59 import ASSIGN


RULE_ID = "R20"
TITLE = "段内功能顺序"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """只报告连续赋值组中已识别的逆向无环依赖。"""
    group = []
    previous = 0
    for item in ASSIGN.finditer(source.code):
        target = re.fullmatch(r"[ \t]*assign[ \t]+(\w+)[ \t]*", source.code[item.start():item.start(1)])
        if not target or source.text[previous:item.start()].strip():
            yield from check_group(source, group)
            group.clear()
        if target:
            group.append((target[1], item.start() + target.start(1), set(re.findall(r"\b\w+\b", item[2]))))
        previous = item.end()
    yield from check_group(source, group)


def check_group(source, group):
    positions = {name: offset for name, offset, _ in group}
    if len(positions) != len(group):
        return
    edges = {name: words & positions.keys() for name, _, words in group}
    for name, offset, _ in group:
        for dependency in sorted(edges[name], key=positions.get):
            if positions[dependency] <= offset:
                continue
            pending, seen = [dependency], set()
            while pending:
                item = pending.pop()
                if item not in seen:
                    seen.add(item)
                    pending.extend(edges[item] - seen)
            if name not in seen:
                row = source.point(positions[dependency])["line"]
                yield Finding(offset, offset+len(name), f"{name} 读取同组后续第 {row} 行定义的 {dependency}，请复核段内顺序。",
                              "review", None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
