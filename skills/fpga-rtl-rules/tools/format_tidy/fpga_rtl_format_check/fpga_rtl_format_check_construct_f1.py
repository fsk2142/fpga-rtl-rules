# -*- coding: utf-8 -*-
"""用途：检查 F1 FSM 分支带块，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import read_list
from fpga_rtl_format_check_layout_r06 import PARAMETER, parameter_field


RULE_ID = "F1"
TITLE = "FSM 分支带块"
CATEGORY = "construct"
COVERAGE = "partial"

LABEL = re.compile(r"(?m)^[ \t]*((?:\w+[ \t]*,[ \t]*)*\w+)[ \t]*:(?![:+\-])")


def case_ranges(code):
    stack = []
    for item in re.finditer(r"\b(?:case[xz]?\s*\(|endcase\b)", code):
        if item[0] == "endcase":
            if stack:
                opening, body, selector = stack.pop()
                yield opening, body, item.start(), selector
        else:
            close, _ = read_list(code, item.end()-1)
            if close is not None:
                stack.append((item.start(), close+1, code[item.end():close].strip()))


def state_symbols(code):
    """绑定枚举类型，或用同一状态写入和 case 常量标签确认传统状态变量。"""
    enums = {}
    for item in re.finditer(r"\btypedef\s+enum\b[^;{}]*\{", code):
        close, members = read_list(code, item.end()-1)
        if close is None:
            continue
        name = re.match(r"\s*(\w+)\s*;", code[close+1:])
        if name:
            enums[name[1]] = {word[0] for a, b in members if (word := re.match(r"\w+", code[a:b].strip()))}
    states = {}
    for typename, allowed in enums.items():
        for item in re.finditer(rf"(?m)^[ \t]*{re.escape(typename)}[ \t]+(\w+)[ \t]*(?:;|=)", code):
            states[item[1]] = allowed
    constants = set()
    for row in code.splitlines():
        if (prefix := PARAMETER.match(row)) and (field := parameter_field(row, prefix)):
            constants.add(row[field[1]:field[2]])
    for _, body, end, selector in case_ranges(code):
        if selector in states or not re.fullmatch(r"\w*state\w*|st_r", selector):
            continue
        labels = {word for label in LABEL.finditer(code, body, end) for word in re.findall(r"\w+", label[1])
                  if word != "default"}
        if labels and labels <= constants and any(
            re.search(rf"\b{re.escape(selector)}\s*(?:<=|=(?!=))\s*{re.escape(label)}\b", code)
            for label in labels
        ):
            states[selector] = labels
    return states


def check(source):
    """仅检查有状态声明证据的 case。"""
    for i, unit in enumerate(source.units):
        base = unit.start()
        end = source.units[i + 1].start() if i + 1 < len(source.units) else len(source.code)
        code = source.code[base:end]
        states = state_symbols(code)
        cases = list(case_ranges(code))
        for start, body, stop, selector in cases:
            if selector not in states:
                continue
            for label in LABEL.finditer(code, body, stop):
                if any(start < nested < label.start() < nested_end < stop for nested, _, nested_end, _ in cases):
                    continue
                names = set(re.findall(r"\w+", label[1]))
                if not names <= states[selector] | {"default"}:
                    continue
                if not re.match(r"\s*begin\b", code[label.end():stop]):
                    yield Finding(base + label.start(1), base + label.end(1), "状态机 case 项的语句体应使用 begin/end。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
