# -*- coding: utf-8 -*-
"""用途：检查 V10b 悬空副标题，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import SUBTITLE, standalone_comments


RULE_ID = "V10b"
TITLE = "悬空副标题"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for i, value, _ in standalone_comments(source):
        if SUBTITLE.fullmatch(value):
            j = i+1
            while j < len(source.lines) and not source.code_lines[j].strip() and not re.match(r"\s*//(?:====|----)", source.lines[j]):
                j+=1
            if j == len(source.lines) or re.match(r"\s*(?://====|end(?:module|package)\b)", source.lines[j]):
                yield source.line(i,"副标题没有可定位的后续代码。")
            elif re.match(r"\s*//----",source.lines[j]):
                yield source.uncertain("连续副标题可能属于分层功能组，需确认归属。",source.starts[i])


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
