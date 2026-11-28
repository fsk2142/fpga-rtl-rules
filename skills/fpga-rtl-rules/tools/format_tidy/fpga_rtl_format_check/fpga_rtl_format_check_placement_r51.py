# -*- coding: utf-8 -*-
"""用途：检查 R51 条件编译指令独立成行并对齐，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import directives


RULE_ID = "R51"
TITLE = "条件编译指令独立成行并对齐"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    stack = []
    for i, name, _ in directives(source):
        col = len(source.lines[i]) - len(source.lines[i].lstrip(" \t"))
        if name in {"ifdef", "ifndef"}:
            stack.append((i, col))
        elif name in {"else", "elsif", "endif"}:
            if not stack:
                yield source.uncertain("条件指令没有可配对的开启行。", source.starts[i])
                continue
            opening, expected = stack[-1]
            if col != expected:
                yield source.line(i, f"条件指令应与第 {opening+1} 行对齐，预期第 {expected+1} 列。")
            if name == "endif":
                stack.pop()
    for i, _ in stack:
        yield source.uncertain("条件指令未找到结束标记。", source.starts[i])


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
