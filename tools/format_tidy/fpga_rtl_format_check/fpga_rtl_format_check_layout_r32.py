# -*- coding: utf-8 -*-
"""用途：检查 R32 并发断言的多行排版，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import concurrent_assertions, read_list


RULE_ID = "R32"
TITLE = "并发断言的多行排版"
CATEGORY = "layout"
COVERAGE = "partial"
EVENT = re.compile(r"\s*@\s*\(")
DISABLE = re.compile(r"\s*disable\s+iff\s*\(")
BODY_OPERATOR = re.compile(r"^( *)(?:&&|\|\|)(?![&|])")


def operator_targets(source):
    """只认领已配对属性体中的行首逻辑运算符。"""
    for match, closing in concurrent_assertions(source):
        if match[1] != "assert":
            continue
        first = source.point(match.start())["line"] - 1
        last = source.point(closing)["line"] - 1
        if first == last:
            continue
        start = match.end()
        for prefix in (EVENT, DISABLE):
            clause = prefix.match(source.code, start, closing)
            if clause:
                end, _ = read_list(source.code, clause.end() - 1)
                if end is None or end >= closing:
                    break
                start = end + 1
        else:
            expression = source.code[start:closing]
            body = source.point(start + len(expression) - len(expression.lstrip()))["line"] - 1
            line = source.code_lines[body]
            indent = len(line) - len(line.lstrip(" "))
            minimum = indent + 4 if body == first else indent
            for row in range(body + 1, last + 1):
                if operator := BODY_OPERATOR.match(source.code_lines[row]):
                    yield row, len(operator[1]), minimum


def check(source):
    """读取共享源码视图并逐条报告。"""
    for match, closing in concurrent_assertions(source):
        row = source.point(closing)["line"] - 1
        if (match[1] == "assert" and source.point(match.start())["line"] - 1 < row
                and re.match(r"[ \t]+else\b", source.code[closing + 1:])):
            yield source.line(row, "已有多行属性的失败动作应另起一行。")
    for row, indent, minimum in operator_targets(source):
        if indent < minimum:
            yield source.line(row, "属性体的续行逻辑运算符不得位于属性体基准缩进左侧。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
