# -*- coding: utf-8 -*-
"""用途：检查 V13 断言注释，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import ASSERTION_FIELD, nearest_comments


RULE_ID = "V13"
TITLE = "断言注释"
CATEGORY = "review"
COVERAGE = "partial"


def check(source):
    """检查紧贴断言的三个说明字段和每个字段的续行列。"""
    continuation = re.compile(r"^[ \t]*//[ \t]*(\S.*)$")
    required = ["用途", "触发", "失败"]
    legacy = dict(zip(("Purpose", "Trigger", "Failure"), required))
    for match in re.finditer(r"^[ \t]*(?:\w+[ \t]*:[ \t]*)?assert[ \t]*(?:property\b|\()", source.code, re.M):
        row = source.point(match.start())["line"] - 1
        labels = []
        text_column = None
        for i in nearest_comments(source, row):
            line = source.lines[i].rstrip("\r\n")
            if labels == required and line.strip() == "//":
                # 三个字段后可用一行空注释引出普通补充说明。
                break
            item = ASSERTION_FIELD.match(line)
            if item:
                labels.append(legacy.get(item[1], item[1]))
                text_column = len(line[:item.start(2)].expandtabs(4))
            elif text_column is not None and (extra := continuation.match(line)):
                actual = len(line[:extra.start(1)].expandtabs(4))
                if actual != text_column:
                    yield source.line(i, f"断言说明续行应与所属字段正文对齐到第 {text_column+1} 列。")
        if labels != required:
            yield source.line(row, "断言上方须依次包含用途、触发、失败三个字段，可对齐续行。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
