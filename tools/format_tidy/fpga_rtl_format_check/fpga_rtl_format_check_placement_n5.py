# -*- coding: utf-8 -*-
"""用途：检查 N5 空段占位，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import directives, section_groups, standalone_comments


RULE_ID = "N5"
TITLE = "空段占位"
CATEGORY = "placement"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    includes = {row for row, name, _ in directives(source) if name == "include"}
    line_comments = {row: value.rstrip() for row, value, _ in standalone_comments(source)}
    block_comments = {source.point(match.start())["line"] - 1 for match in source.comments
                      if match[0].startswith("/*")}
    for _, stop, boxes in section_groups(source):
        for j, (i, name) in enumerate(boxes):
            end = boxes[j+1][0]-1 if j+1 < len(boxes) else stop
            active = any(row.strip() and not re.match(r"\s*end(?:module|package|interface)\b", row) for row in source.code_lines[i+2:end])
            rows = [(n, line_comments[n]) for n in range(i + 2, end) if n in line_comments]
            none = [n for n, row in rows if row == "// None."]
            # Other 可承载有事实内容的模块级附注。
            if name == "Other" and any(re.search(r"[A-Za-z\u3400-\u9fff]", row[2:])
                                        for _, row in rows if row != "// None."):
                active = True
            if not active and any(i + 2 <= row < end for row in includes):
                yield source.uncertain("段内包含文件未展开，空段状态待确认。", source.starts[i])
            elif active and none:
                yield source.line(none[0], "有实际 RTL 的段不应保留空段占位。")
            elif not active and (len(none) != 1 or len(rows) != 1 or any(i + 2 <= row < end for row in block_comments)):
                yield source.line(i, f"空段 {name} 应只保留一行 // None.。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
