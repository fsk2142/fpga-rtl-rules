# -*- coding: utf-8 -*-
"""用途：检查 V9 单一过程驱动目标，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import indentation, processes, writes


RULE_ID = "V9"
TITLE = "单一过程驱动目标"
CATEGORY = "construct"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    declared = None
    for opening, end in processes(source):
        if end is None:
            yield source.uncertain("过程跨条件区或块无法配对，需要语法分析。", opening.start())
            continue
        names = {}
        for name, _, start, stop, local in writes(source, opening, end):
            if not local:
                names.setdefault(name, (start, stop))
        if len(names) > 1:
            a, b = list(names.values())[1]
            locations = "、".join(f"{name}（第 {source.point(start)['line']} 行）"
                                for name, (start, _) in names.items())
            if opening[1] != "always_ff" and declared is None:
                direct = set()
                for _ in indentation(source, direct):
                    pass
                declared = {}
                for row in direct:
                    item = re.match(r"\s*(?:logic|wire|reg|bit)\s+(?:\[[^\]]+\]\s*)*(\w+)\s*(?:;|=|\[)",
                                    source.code_lines[row])
                    if item:
                        declared[item[1]] = declared.get(item[1], 0) + 1
            if opening[1] == "always_ff" or all(declared.get(name) == 1 for name in names):
                line = source.point(opening.start())["line"]
                yield Finding(a, b, f"第 {line} 行的 {opening[1]} 写入多个目标：{locations}。每块只允许一个写目标。")
            else:
                yield Finding(a, b, f"同一过程存在多个候选写目标：{locations}。请核对各目标绑定。", "review", None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
