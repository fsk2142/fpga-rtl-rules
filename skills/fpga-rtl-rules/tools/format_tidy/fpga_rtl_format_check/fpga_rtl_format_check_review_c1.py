# -*- coding: utf-8 -*-
"""用途：检查 C1 注释内容，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import ASSERTION_FIELD, SUBLIKE, standalone_comments


RULE_ID = "C1"
TITLE = "注释内容"
CATEGORY = "review"
COVERAGE = "partial"

ENGLISH_WORD = re.compile(r"\b[a-z]{2,}\b", re.I)
CHINESE = re.compile(r"[\u3400-\u9fff]")
TOOL_COMMENT = re.compile(
    r"\s*(?:verilator|synopsys|synthesis|pragma|lint_(?:on|off)|translate_(?:on|off)|fmt\s*:\s*ignore\b)",
    re.I,
)
HISTORICAL = re.compile(
    r"\b(?:used to|earlier version|see the note above|post-route measured)\b"
    r"|以前(?:是|接|用)|早期版本|见(?:上文|上方说明)|布线后实测",
    re.I,
)


def check(source):
    """核对注释内容，并报告疑似遗留的纯英文说明。"""
    for i,value,_ in standalone_comments(source):
        if HISTORICAL.search(value):
            yield source.line(i,"说明可能保留旧改动记录或依赖相对位置，请核对当前用途。","review",None)
    frame_rows = {i for title, _ in source.boxes for i in range(title - 1, title + 2)}
    for comment in source.comments:
        if comment.start() < source.header_limit:
            continue
        row = source.point(comment.start())["line"] - 1
        if row in frame_rows or SUBLIKE.match(comment[0]):
            continue
        body = comment[0][2:].strip()
        if body == "None." or TOOL_COMMENT.match(body):
            continue
        field = ASSERTION_FIELD.match(comment[0])
        if field:
            body = field[2]
        if not CHINESE.search(body) and len(ENGLISH_WORD.findall(body)) >= 5:
            yield source.line(row, "正文疑似仍为英文，请核对并改用中文说明。", "review", None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
