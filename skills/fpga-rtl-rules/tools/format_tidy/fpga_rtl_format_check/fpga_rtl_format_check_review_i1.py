# -*- coding: utf-8 -*-
"""用途：检查 I1 分组与说明准确性，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import nearest_comments, processes


RULE_ID = "I1"
TITLE = "分组与说明准确性"
CATEGORY = "review"
COVERAGE = "partial"


def check(source):
    """核对注释明确点名的复位信号及其判断极性。"""
    condition = re.compile(r"\s*if\s*\(\s*(!?)\s*(\w+)\s*\)")
    for opener, end in processes(source):
        if end is None:
            continue
        test = condition.match(source.code, opener.end(), end)
        if not test:
            continue
        row = source.point(opener.start())["line"] - 1
        name = test[2]
        if not re.search(r"\b(?:posedge|negedge)\s+" + re.escape(name) + r"\b", opener[0]):
            continue
        claim = re.compile(r"\b" + re.escape(name) + r"\b[ \t]*(?:为|是)?[ \t]*(低有效|高有效|active-low|active-high)", re.I)
        expect = "低" if test[1] else "高"
        for note in nearest_comments(source, row):
            if match := claim.search(source.lines[note]):
                actual = "低" if match[1].lower() in {"低有效", "active-low"} else "高"
                if actual != expect:
                    yield source.line(note, f"说明的 {name} 极性与第 {row + 1} 行过程的复位分支不符。", "review", None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
