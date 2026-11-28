# -*- coding: utf-8 -*-
"""用途：检查 R13 信号词形与行为命名，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import run


RULE_ID = "R13"
TITLE = "信号词形与行为命名"
CATEGORY = "naming"
COVERAGE = "candidate"

PATTERN = re.compile(r"(?<!\.)\b\w+_(?:count|error|q_\w+)\b(?!\s*\()")
SUBPROGRAM = re.compile(r"\b(?:function|task)\b[^;(\r\n]*?\b(\w+)\s*(?:\(|;)")


def check(source):
    """读取共享源码视图并逐条报告。"""
    subprograms = set(SUBPROGRAM.findall(source.code))
    for match in PATTERN.finditer(source.code):
        if match[0] not in subprograms:
            yield source.uncertain("语义词形需区分内部信号、子程序及协议词。", match.start())
            return
    if re.search(r"\x60\w+", source.code):
        yield source.uncertain("含未展开宏，本规则的目标可能不在原始文本中。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
