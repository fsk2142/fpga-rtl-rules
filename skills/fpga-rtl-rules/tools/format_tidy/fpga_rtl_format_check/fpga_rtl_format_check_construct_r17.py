# -*- coding: utf-8 -*-
"""用途：检查 R17 生成块命名，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import processes, read_list


RULE_ID = "R17"
TITLE = "生成块命名"
CATEGORY = "construct"
COVERAGE = "partial"


def check(source):
    """检查显式生成区内的条件、循环和 else 分支名称。"""
    always_ranges = {opening.start(): stop for opening, stop in processes(source) if stop is not None}
    subprogram_ranges = [
        (item.start(), item.end())
        for item in re.finditer(r"(?ms)^[ \t]*(function|task)\b.*?\bend\1\b", source.code)
    ]
    for generation in re.finditer(r"(?ms)^[ \t]*generate\b(.*?)^[ \t]*endgenerate\b", source.code):
        body = source.code[generation.start(1):generation.end(1)]
        process_starts = re.finditer(r"(?m)^[ \t]*(?:always(?:_ff|_comb|_latch)?|initial|final)\b", body)
        unknown = next((generation.start(1) + item.start() for item in process_starts
                        if generation.start(1) + item.start() not in always_ranges), None)
        if unknown is not None:
            yield source.uncertain("生成区含边界未定位的过程体，需复核生成块名称。", unknown)
            continue
        scopes = [*always_ranges.items(), *subprogram_ranges]
        control_pattern = (
            r"(?m)^[ \t]*(?:end[ \t]+)?(?:else[ \t]+)?(?:if|for)\s*\("
            r"|^[ \t]*(?:end[ \t]+)?else[ \t]+(?=begin\b)"
        )
        for control in re.finditer(control_pattern, body):
            start = generation.start(1) + control.start()
            if any(a <= start <= b for a, b in scopes):
                continue
            body_start = generation.start(1) + control.end()
            if control[0].endswith("("):
                close, _ = read_list(source.code, body_start-1, allow_semicolon=True)
                if close is None or close >= generation.end(1):
                    yield source.uncertain("生成分支条件的括号无法配对。", start)
                    continue
                body_start = close+1
            block = re.match(r"\s*(begin)\b(?:[ \t]*:[ \t]*\w+)?", source.code[body_start:generation.end(1)])
            if block and ":" not in block[0]:
                yield Finding(body_start+block.start(1), body_start+block.end(1), "显式生成分支需要 begin : 名称。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
