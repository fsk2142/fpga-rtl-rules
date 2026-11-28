# -*- coding: utf-8 -*-
"""用途：检查 R07 实例端口列，输出可定位的源码诊断。"""

import re
from collections import Counter

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import instances, read_list


RULE_ID = "R07"
TITLE = "实例端口列"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """按实例检查左括号固定列和右括号公共列。"""
    for _, panels in instances(source):
        rows = []
        for opening, closing, _, items in panels:
            if source.point(opening)["line"] == source.point(closing)["line"]:
                continue
            for start, stop in items:
                entry = re.match(r"[ \t\r\n]*\.(\w+)[ \t]*\(", source.code[start:stop])
                if not entry:
                    continue
                left = start + entry.end() - 1
                right, _ = read_list(source.code, left)
                if right is None or right >= stop or source.point(left)["line"] != source.point(right)["line"]:
                    yield source.uncertain("该连接项跨行或括号不完整，右括号公共列待确认。", left)
                    continue
                name_end = source.point(start + entry.end(1))["column"] - 1
                value = source.text[left+1:right].strip()
                rows.append((left, right, name_end, value))
        if not rows:
            continue
        left_column = max(68, max((name_end // 4 + 1) * 4 for _, _, name_end, _ in rows))
        min_right = left_column + max(3 + len(value) if value else 2 for _, _, _, value in rows)
        right_columns = Counter(source.point(right)["column"] - 1 for _, right, _, _ in rows)
        eligible = {col: count for col, count in right_columns.items() if col >= min_right}
        right_column = min(eligible, key=lambda col: (-eligible[col], col)) if eligible else (min_right + 3) // 4 * 4
        for left, right, _, _ in rows:
            for pos, expected, label in ((left, left_column, "左括号"), (right, right_column, "右括号")):
                actual = source.point(pos)["column"] - 1
                if actual != expected:
                    yield Finding(pos, pos + 1, f"同一例化的{label}应对齐到第 {expected + 1} 列，实际为第 {actual + 1} 列。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
