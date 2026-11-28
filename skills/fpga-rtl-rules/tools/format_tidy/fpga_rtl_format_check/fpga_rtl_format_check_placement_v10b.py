# -*- coding: utf-8 -*-
"""用途：检查 V10b 悬空副标题，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import SUBTITLE, directives, section_groups, standalone_comments, subtitle_shape


RULE_ID = "V10b"
TITLE = "悬空副标题"
CATEGORY = "placement"
COVERAGE = "partial"
SCOPE_EXIT = re.compile(r"\s*end(?:module|package|interface|generate|function|task|case|property|sequence|class)?\b")
UNIT_EXIT = re.compile(r"\s*end(?:module|package|interface)\b")
MACRO = re.compile(r"[A-Za-z_][\w$]*", re.ASCII)
LOCALPARAM = re.compile(r"\s*localparam\b")


def single_branch_ends(preprocessor):
    """定位无替代分支、语法完整的 ifdef/ifndef 区间。"""
    pending = []
    ends = {}
    for row, (name, value) in preprocessor.items():
        if name in {"ifdef", "ifndef"}:
            pending.append(row if MACRO.fullmatch(value) else None)
        elif name in {"else", "elsif"} and pending:
            pending[-1] = None
        elif name == "endif" and pending:
            start = pending.pop()
            if start is not None and not value:
                ends[start] = row
    return ends


def check(source):
    """读取共享源码视图并逐条报告。"""
    comments = {i: value for i, value, match in standalone_comments(source)
                if match.start() >= source.header_limit}
    titles = {i for i, value in comments.items() if SUBTITLE.fullmatch(value) or subtitle_shape(value)}
    frames = {i for i, value in comments.items() if value.startswith("//====")}
    preprocessor = {i: (name, value) for i, name, value in directives(source)}
    branch_ends = single_branch_ends(preprocessor)
    code = source.code_lines

    def next_boundary(i):
        while i < len(code) and i not in titles and i not in frames and not code[i].strip():
            i += 1
        return i

    def has_code(i):
        return i < len(code) and i not in titles and i not in frames and not SCOPE_EXIT.match(code[i])

    def explanation_boundary(parent, subtitle, child):
        between = [row for row in range(parent + 1, child + 1) if row in preprocessor]
        if not between:
            return subtitle
        if len(between) != 1:
            return None
        opening = between[0]
        ending = branch_ends.get(opening)
        if opening < subtitle and ending is not None and child < ending:
            if not any(row in frames or UNIT_EXIT.match(code[row]) for row in range(opening + 1, ending)):
                return opening
        return None

    section_openers = {next_boundary(i + 2) for i, _ in source.boxes
                       if i - 1 in frames and i + 1 in frames}
    parameter_ranges = []
    for _, unit_end, boxes in section_groups(source):
        for (row, name), (next_row, _) in zip(boxes, [*boxes[1:], (unit_end, "")]):
            if name == "Local Parameters" and row - 1 in frames and row + 1 in frames:
                parameter_ranges.append((row + 2, next_row))

    def follows_closed_parameter_group(parent, child):
        for start, stop in parameter_ranges:
            if not start < parent < child < stop or source.lines[parent - 1].strip():
                continue
            previous = parent - 2
            while previous >= start and not code[previous].strip():
                previous -= 1
            return (previous >= start and LOCALPARAM.match(code[previous]) and code[previous].rstrip().endswith(";")
                    and LOCALPARAM.match(code[child])
                    and not SCOPE_EXIT.search(code[previous])
                    and not any(row in preprocessor for row in range(previous, parent)))
        return False

    for i in sorted(titles):
        if not SUBTITLE.fullmatch(comments[i]):
            continue
        target = next_boundary(i + 1)
        if target in titles:
            child_target = next_boundary(target + 1)
            stop = explanation_boundary(i, target, child_target)
            explained = stop is not None and any(
                re.match(r"//[ \t]+\S", comments.get(row, "")) and comments[row].strip() != "// None."
                for row in range(i + 1, stop))
            if (explained and has_code(child_target)
                    and (i in section_openers or follows_closed_parameter_group(i, child_target))):
                continue
            yield source.uncertain("连续副标题可能属于分层功能组，需确认归属。", source.starts[i])
        elif not has_code(target):
            yield source.line(i, "副标题没有可定位的后续代码。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
