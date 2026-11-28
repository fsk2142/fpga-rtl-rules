# -*- coding: utf-8 -*-
"""用途：检查 F2 FSM 转移写法，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_check_construct_f1 import state_symbols


RULE_ID = "F2"
TITLE = "FSM 转移写法"
CATEGORY = "construct"
COVERAGE = "partial"


def check(source):
    """从赋值左值和三目分支辨认状态转移。"""
    for i, unit in enumerate(source.units):
        base = unit.start()
        end = source.units[i + 1].start() if i + 1 < len(source.units) else len(source.code)
        code = source.code[base:end]
        states = state_symbols(code)
        for item in re.finditer(r"(?m)^[ \t]*(\w+)[ \t]*(?:<=|=(?!=))([^;]*);", code):
            target = item[1]
            allowed = states.get(target) or states.get(re.sub(r"_(?:nxt|next)$", "", target))
            if allowed and (branches := re.search(r"\?\s*(\w+)\s*:\s*(\w+)\s*\)*\s*$", item[2])):
                if {branches[1], branches[2]} <= (allowed | {target}):
                    start = base + item.start(2) + branches.start()
                    yield Finding(start, start + 1, "状态转移选择应写成明确的控制分支。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
