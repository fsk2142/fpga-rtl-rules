# -*- coding: utf-8 -*-
"""用途：定位模块 ANSI 输入端口的默认值，供接口复核。"""

import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import ansi_port_spans, read_list


RULE_ID = "O01"
TITLE = "输入端口默认值审查"
CATEGORY = "other"
COVERAGE = "partial"

DIRECTION = re.compile(r"\s*(input|output|inout|ref)\b")
IDENTIFIER = re.compile(r"[A-Za-z_][\w$]*")


def default_assignment(code):
    """略过声明维度内的比较等号，返回声明名和默认值起点。"""
    parts = []
    start = 0
    offset = 0
    while offset < len(code):
        char = code[offset]
        if char in "[(":
            closing, _ = read_list(code, offset)
            if closing is None:
                return None, []
            parts.extend(IDENTIFIER.finditer(code, start, offset))
            offset = start = closing + 1
            continue
        if char == "=":
            parts.extend(IDENTIFIER.finditer(code, start, offset))
            return offset, parts
        offset += 1
    parts.extend(IDENTIFIER.finditer(code, start))
    return None, parts


def check(source):
    """检查可确认的模块端口，不进入函数和任务签名。"""
    for _, entries in ansi_port_spans(source):
        direction = None
        for start, end in entries:
            code = source.code[start:end]
            explicit = DIRECTION.match(code)
            origin = explicit.end() if explicit else 0
            equal, names = default_assignment(code[origin:])
            if explicit:
                direction = explicit[1]
            elif len(names) != 1 or "." in code[:equal]:
                direction = None
            if equal is None or not names or direction not in {"input", "inout"}:
                continue
            name = names[-1]
            value = source.text[start+origin+equal+1:end].strip()
            if value:
                yield Finding(start+origin+name.start(), start+origin+name.end(),
                              f"{name[0]} 是 {direction} 端口，默认值为 {value}。请核对接口是否允许调用方省略此端口。",
                              "warning", "general")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))

