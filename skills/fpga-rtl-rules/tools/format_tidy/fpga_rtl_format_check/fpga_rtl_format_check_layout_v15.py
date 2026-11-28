# -*- coding: utf-8 -*-
"""用途：检查 V15 行宽，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import ASSERTION_FIELD, read_list
from fpga_rtl_format_check_layout_r06 import PARAMETER, parameter_field
from fpga_rtl_format_check_layout_v25 import LIMIT, display_width


RULE_ID = "V15"
TITLE = "行宽"
CATEGORY = "layout"
COVERAGE = "partial"

CODE_LIMIT = 128
PARAMETER_RHS_COLUMN = 20
PROTECTED_COMMENT = re.compile(
    r"//\s*(?:[=-]{2,}|(?:[A-Z][A-Z0-9_]*(?:_EXEMPT|_ALLOW))\s*:|"
    r"(?:synthesis|synopsys|verilator|pragma|cadence|altera|xilinx|vivado)\s+(?=[a-z_])|"
    r"translate_(?:on|off)\b)"
)
COMMENT_PREFIX = re.compile(r"[ \t]*//[ \t]*(?:(?:\d+[.)]|[-*])[ \t]+)?")
COMMENT_TOKEN = re.compile(r"\x60[^\x60]+\x60|[A-Za-z0-9_$.'\x60]+(?:[-/+<>=:&|][A-Za-z0-9_$.'\x60]+)*|\s+|.")
PUNCTUATION = tuple("，。；：、！？）】》、")


def fold_comment(line):
    """只在记号边界折行，断言字段的续行与字段正文同列。"""
    field = ASSERTION_FIELD.match(line)
    first = line[:field.start(2)] if field else COMMENT_PREFIX.match(line)[0]
    follow = first[:first.index("//") + 2] + " " * (len(first) - first.index("//") - 2)
    body = line[len(first):]
    result = []
    prefix = first
    while display_width(prefix + body) > LIMIT:
        choices = []
        for item in COMMENT_TOKEN.finditer(body):
            end = item.end()
            if display_width(prefix + body[:end]) > LIMIT:
                break
            if not item[0].isspace() and not body[end:].lstrip().startswith(PUNCTUATION):
                choices.append(end)
        if not choices:
            return None
        stop = choices[-1]
        natural = [end for end in choices if body[end-1] in PUNCTUATION
                   and display_width(body[end:stop]) <= 14]
        if natural:
            stop = natural[-1]
        result.append((prefix + body[:stop]).rstrip())
        prefix = follow
        body = body[stop:].lstrip()
    return [*result, prefix + body]


def comment_width_findings(source):
    """定位普通行注释的超宽位置，并提供独立注释的安全折行候选。"""
    boxes = {row for row, _ in source.boxes}
    for item in source.comments:
        if not item[0].startswith("//") or item.start() < source.header_limit or PROTECTED_COMMENT.match(item[0]):
            continue
        row = source.point(item.start())["line"] - 1
        if row in boxes:
            continue
        base = source.starts[row]
        standalone = not source.text[base:item.start()].strip()
        start = base if standalone else item.start()
        line = source.text[start:item.end()].rstrip()
        width = display_width(line)
        if width <= LIMIT:
            continue
        index = next(i for i in range(len(line)) if display_width(line[:i+1]) > LIMIT)
        folded = fold_comment(line) if standalone else None
        if folded:
            hit = Finding(start + index, item.end(), f"注释显示宽度 {width}，超过 {LIMIT} 列。")
        else:
            hit = Finding(start + index, item.end(), f"注释显示宽度 {width}，超过 {LIMIT} 列，折行边界需复核。",
                          "review", None)
        yield hit, start, item.end(), folded


def parameter_fold(code, raw):
    """查找单条超宽参数的等号后断点，不改参数表字段列位。"""
    keyword = PARAMETER.match(code)
    field = parameter_field(code, keyword) if keyword else None
    assigned = re.match(r"[ \t]*=[ \t]+(?=\S)", code[field[2]:]) if field else None
    if not assigned or re.search(r"//|/\*|\x60", raw):
        return None
    start = field[2] + assigned.end()
    equal_end = raw.rfind("=", field[2], start) + 1
    rhs = raw[start:]
    if not rhs.rstrip().endswith((";", ",")):
        return None
    # 只处理单项，避免把同一物理行的后续声明并入右值。
    expr = "(" + code[start:].rstrip().removesuffix(";").removesuffix(",") + ")"
    closing, items = read_list(expr, 0)
    if closing != len(expr)-1 or len(items) != 1:
        return None
    if len(raw[:equal_end].expandtabs(4)) <= CODE_LIMIT and PARAMETER_RHS_COLUMN + len(rhs.expandtabs(4)) <= CODE_LIMIT:
        return equal_end, start
    return None


def check(source):
    """在第一个超限字符处报告，并识别可保留声明名列位的折行。"""
    string_rows = {
        source.point(region.start())["line"] - 1
        for region in source.regions if region.lastgroup == "string"
    }
    yield from (hit for hit, _, _, _ in comment_width_findings(source))
    line_comments = {source.point(item.start())["line"] - 1: item.start()
                     for item in source.comments if item[0].startswith("//")}
    for row, line in enumerate(source.lines):
        base = source.starts[row]
        raw = line[:line_comments.get(row, base + len(line)) - base].rstrip(" \t\r\n")
        width = len(raw.expandtabs(4))
        if width <= CODE_LIMIT:
            continue
        column = 0
        for index, char in enumerate(raw):
            column += 4 - column % 4 if char == "\t" else 1
            if column > 128:
                break
        start, end = base + index, base + len(raw)
        code = source.code_lines[row].rstrip("\r\n")
        parameter = PARAMETER.match(code)
        if parameter and parameter_fold(code, raw):
            yield Finding(start, end, f"行宽 {width}，超过 128 列。保留参数名列位，在赋值号后拆行，右值从第 21 列开始。")
            continue
        if parameter or re.match(r"\s*(?:input|output|inout)\b", code) or row in string_rows:
            yield Finding(start, end, f"行宽 {width}。需核对是否能保留名称列位折行，或是否命中例外。",
                          "review", None)
        else:
            yield Finding(start, end, f"行宽 {width}，超过 128 列。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
