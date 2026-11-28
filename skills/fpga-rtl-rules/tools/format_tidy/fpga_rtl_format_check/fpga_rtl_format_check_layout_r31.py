# -*- coding: utf-8 -*-
"""用途：检查 R31 多行函数和任务形参表，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import read_list
from fpga_rtl_format_check_layout_r06 import (
    EXPLICIT_TYPE, PORT, QUALIFIER, aligned_column, check_fields, skip_space,
)


RULE_ID = "R31"
TITLE = "多行函数和任务形参表"
CATEGORY = "layout"
COVERAGE = "partial"

HEADER = re.compile(r"(?m)^([ \t]*)(function|task)\b[^\r\n;()]*\(")
NAME = re.compile(r"[A-Za-z_][\w$]*")


def fields(line, start, origin, width_column, name_column):
    """从显式类型开始定位位宽和名称，偏移量相对于声明头。"""
    result = []
    kind = EXPLICIT_TYPE.match(line, start)
    if not kind:
        return result
    end = kind.end()
    offset = skip_space(line, end)
    while qualifier := QUALIFIER.match(line, offset):
        end = qualifier.end()
        offset = skip_space(line, end)
    occupied = origin + len(line[start:end].expandtabs(4))
    first_width = offset
    width_end = offset
    while offset < len(line) and line[offset] == "[":
        close, _ = read_list(line, offset)
        if close is None:
            return []
        width_end = close + 1
        offset = skip_space(line, width_end)
    if width_end > first_width:
        target = aligned_column(width_column, occupied)
        result.append(("子程序位宽", first_width, width_end, target))
        occupied = target + len(line[first_width:width_end].expandtabs(4))
    name = NAME.match(line, offset)
    if name and re.match(r"[ \t]*(?:[\[=;,]|$)", line[name.end():]):
        return [("子程序类型", kind.start(), kind.end(), origin), *result,
                ("子程序信号名", name.start(), name.end(), aligned_column(name_column, occupied))]
    return []


def check(source):
    """读取共享源码视图并逐条报告。"""
    for m in HEADER.finditer(source.code):
        end,items=read_list(source.code,m.end()-1)
        if end is None or source.point(end)["line"]==source.point(m.start())["line"]:
            continue
        indent = len(m[1].expandtabs(4))
        end_row = source.point(end)["line"] - 1
        close_line = source.code_lines[end_row].rstrip("\r\n")
        expected = indent + (4 if m[2] == "function" else 0)
        close_pos = end - source.starts[end_row]
        if (not re.fullmatch(r"[ \t]*\)[ \t]*;[ \t]*", close_line)
                or len(close_line[:close_pos].expandtabs(4)) != expected):
            yield Finding(end, end+1, f"多行子程序闭表 ); 应独立成行，并从第 {expected+1} 列开始。")
        seen=set()
        for a,b in items:
            item=re.search(r"\S",source.code[a:b])
            if item:
                offset=a+item.start()
                line=source.point(offset)["line"]
                if line in seen or line == source.point(m.start())["line"]:
                    yield Finding(offset,b,"多行子程序形参表每个顶层形参单独起行。")
                    continue
                seen.add(line)
                row = line - 1
                code = source.code_lines[row].rstrip("\r\n")
                if direction := PORT.match(code):
                    direction_offset = direction.start(1)
                    formals = [("子程序形参方向", direction_offset, direction.end(1), indent+4)]
                    formals.extend(fields(code, skip_space(code,direction.end()), indent+16, indent+24, indent+68))
                    yield from check_fields(code, source.starts[row], formals)
        body_has_statements = False
        for row in range(end_row+1, len(source.code_lines)):
            code = source.code_lines[row].rstrip("\r\n")
            if not code.strip():
                continue
            start = skip_space(code,0)
            if not EXPLICIT_TYPE.match(code,start) or not code.rstrip().endswith(";"):
                break
            # 局部声明的行首层级由 R05 检查，R31 只管字段间距。
            #
            # 用户口径（2026-11-26）：局部声明的类型/位宽/名称用工程固定列
            # （第 17 / 25 / 69 列），不是「相对声明头 + 5 / +13 / +57」。
            # 声明之前已有可综合语句时整行跟着语句缩进走，列位仍是同一组的相对偏移。
            #
            # origin 是「类型列」，位宽 = origin + 8、名称 = origin + 52
            # （indent 为 0 时正好是 16 / 24 / 68，与 R06 的工程列一致）。
            # 相对子程序声明头的工程列：类型 +16、位宽 +24、名称 +68。
            # 声明头在 0 列时就是第 17 / 25 / 69 列 —— 与 R06 的模块直属声明列同一组。
            # 与 R05 用同一份模型（用户口径 2026-11-26）：
            #   * 顶格子程序（声明头在第 1 列）：绝对工程列 16 / 24 / 68；
            #   * 缩在容器里的子程序（如包内）：相对声明头 +4 / +12 / +56。
            # 两条规则必须算出同一组列，否则同一行会被它们以两种错法各报一次。
            base = 16 if indent == 0 else indent + 4
            locals_ = fields(code, start, base, base + 8, base + 52)
            yield from check_fields(code, source.starts[row], locals_[1:])


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
