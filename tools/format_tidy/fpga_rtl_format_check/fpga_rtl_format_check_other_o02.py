# -*- coding: utf-8 -*-
"""用途：检查 O02 命名例化中遗漏或留空的必接输入。"""

import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import ansi_port_lists, instances


RULE_ID = "O02"
TITLE = "例化输入端口遗漏与空接"
CATEGORY = "other"
COVERAGE = "partial"

DIRECTION = re.compile(r"(input|output|inout|ref)\b")
IDENTIFIER = re.compile(r"[A-Za-z_][\w$]*")
PORT_NAME = re.compile(r"(?<![\w$])[A-Za-z_][\w$]*\s*$")
NAMED = re.compile(r"\s*\.(?P<name>[A-Za-z_][\w$]*)\s*\((?P<expr>[\s\S]*)\)\s*")


def required_inputs(entries):
    """记录没有默认值的 ANSI 输入，支持同一声明中的连续名字。"""
    direction = None
    for declaration, _ in entries:
        left, default, _ = declaration.partition("=")
        if explicit := DIRECTION.match(left):
            direction = explicit[1]
            left = re.sub(r"\[[^\[\]]*\]", " ", left[explicit.end():]).strip()
            name = PORT_NAME.search(left)
            if name is None or any(char in left for char in "[]()\\\x60"):
                direction = None
                continue
            name = name[0].strip()
        elif IDENTIFIER.fullmatch(left.strip()):
            name = left.strip()
        else:
            direction = None
            continue
        if direction == "input" and not default:
            yield name


def check(source):
    """只检查可绑定的命名连接及空连接表。"""
    index = source.input_instance_ports
    if index is None:
        index = {}
        for name, entries in ansi_port_lists(source):
            index[name] = [] if name in index else sorted(required_inputs(entries))
    literals = [region.start() for region in source.regions if region.lastgroup in {"string", "escaped"}]
    for start, panels in instances(source):
        item = re.match(r"[ \t]*(\w+)", source.code[start:])
        module = item[1]
        required = index.get(module)
        if not required:
            continue
        opening, closing, _, fields = panels[-1]
        if any(start <= region.start() < closing and region.lastgroup == "directive" for region in source.regions):
            continue
        given = {}
        if not source.code[opening + 1:closing].strip() and not any(opening < pos < closing for pos in literals):
            fields = []
        for first, last in fields:
            port = NAMED.fullmatch(source.code[first:last])
            if not port or port["name"] in given:
                break
            a, b = (first + offset for offset in port.span("expr"))
            given[port["name"]] = (first + port.start("name"),
                                   bool(port["expr"].strip() or any(a <= pos < b for pos in literals)))
        else:
            fields = []
        if fields:
            continue
        for name in required:
            if name not in given:
                yield Finding(opening + 1, opening + 1, f"{module} 的必接输入 {name} 未出现在连接表中。")
            elif not given[name][1]:
                pos = given[name][0]
                yield Finding(pos, pos + len(name), f"{module} 的必接输入 {name} 连接为空。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))

