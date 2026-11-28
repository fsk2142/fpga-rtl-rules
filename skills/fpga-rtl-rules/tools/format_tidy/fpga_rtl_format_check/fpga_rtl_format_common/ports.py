# -*- coding: utf-8 -*-
"""在可确定的条件编译分支内识别命名端口。"""

from dataclasses import dataclass
from itertools import product
import re

from . import DIRECTIVE
from .layout import read_list


NAMED_PORT = re.compile(r"\s*\.([A-Za-z_][\w$]*)\s*\(")
CONDITIONAL = re.compile(r"[ \t]*`(?:(ifdef|ifndef)[ \t]+([A-Za-z_][\w$]*)|(else|endif))"
                         r"[ \t]*(?://[^\r\n]*|/\*[^\r\n]*\*/[ \t]*)?")
MAX_CONDITION_SYMBOLS = 6
MAX_CONDITION_DEPTH = 16


@dataclass(frozen=True)
class Connection:
    name: str
    name_start: int
    expression: str
    start: int
    end: int


def named_connections(code, opening, fields, literals):
    if not code[1:-1].strip():
        return ()
    connections = []
    for first, last in fields:
        field = code[first:last]
        port = NAMED_PORT.match(field)
        end = read_list(field, port.end() - 1)[0] if port else None
        if end is None or field[end + 1:].strip():
            connections.append(None)
            continue
        raw = field[port.end():end]
        expression = raw.strip()
        start = opening + first + port.end() + len(raw) - len(raw.lstrip())
        stop = start + len(expression)
        if stop - 1 in literals:
            stop = literals[stop - 1]
        connections.append(Connection(port[1], opening + first + port.start(1), expression, start, stop))
    return tuple(connections)


def conditional_fragments(code, opening, directives):
    """为指令间的源码片段记录宏条件，重复宏名共享赋值。"""
    stack = []
    fragments = []
    symbols = set()
    first = 0
    for region in directives:
        match = CONDITIONAL.fullmatch(region[0])
        last = region.start() - opening
        if not match or last <= 0 or region.end() - opening >= len(code):
            return None
        fragments.append((code[first:last], tuple((name, active) for name, active, _ in stack)))
        fragments.append((code[last:region.end() - opening], ()))
        first = region.end() - opening
        if name := match[2]:
            stack.append((name, match[1] == "ifdef", False))
            symbols.add(name)
            if len(symbols) > MAX_CONDITION_SYMBOLS or len(stack) > MAX_CONDITION_DEPTH:
                return None
        elif not stack:
            return None
        elif match[3] == "endif":
            stack.pop()
        else:
            name, active, seen_else = stack[-1]
            if seen_else:
                return None
            stack[-1] = name, not active, True
    if stack:
        return None
    fragments.append((code[first:], ()))
    return fragments, sorted(symbols)


def depends_on_outer_condition(source, opening, symbols):
    """检查表中同名宏是否影响表外的任一包围分支。"""
    closed = 0
    for region in reversed(source.regions):
        if region.start() >= opening or region.lastgroup != "directive":
            continue
        match = DIRECTIVE.match(region[0])
        directive = match[1]
        if directive == "endif":
            closed += 1
        elif closed and directive in {"ifdef", "ifndef"}:
            closed -= 1
        elif not closed and directive in {"ifdef", "ifndef", "elsif"}:
            name = re.match(r"[A-Za-z_][\w$]*", match[2] or "")
            if name and name[0] in symbols:
                return True
    return False


def named_port_tables(source, panel):
    """返回保留源码坐标的连接表。预处理边界不明返回 None，普通非命名项在表中记 None。"""
    opening, closing, _, entries = panel
    regions = [r for r in source.regions if opening < r.start() < closing]
    directives = [r for r in regions if r.lastgroup == "directive"]
    literals = {r.start(): r.end() for r in regions if r.lastgroup in {"string", "escaped"}}
    # 只恢复保护区起点，保留连接是否有值并避免让内部符号影响分隔。
    code = list(source.code[opening:closing + 1])
    for start in literals:
        code[start - opening] = source.text[start]
    code = "".join(code)
    if not directives:
        fields = [(a - opening, b - opening) for a, b in entries]
        return [named_connections(code, opening, fields, literals)]

    parsed = conditional_fragments(code, opening, directives)
    if parsed is None:
        return None
    fragments, symbols = parsed
    if depends_on_outer_condition(source, opening, symbols):
        return None
    tables = []
    for values in product((False, True), repeat=len(symbols)):
        defined = dict(zip(symbols, values))
        branch = "".join(text if all(defined[name] == active for name, active in conditions) else " " * len(text)
                         for text, conditions in fragments)
        end, fields = read_list(branch, 0)
        if end != len(branch) - 1 or "`" in branch:
            return None
        connections = named_connections(branch, opening, fields, literals)
        if None in connections or len({item.name for item in connections}) != len(connections):
            return None
        if connections not in tables:
            tables.append(connections)
    return tables
