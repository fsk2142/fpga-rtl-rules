# -*- coding: utf-8 -*-
"""用途：检查 V10c 标题下说明，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import SUBTITLE, blocks, nearest_comments


RULE_ID = "V10c"
TITLE = "标题下说明"
CATEGORY = "review"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for i in blocks(source):
        rows = nearest_comments(source,i)
        for j in reversed(rows):
            if SUBTITLE.fullmatch(source.lines[j].strip()):
                if not any(re.match(r"\s*// \S",source.lines[k]) and source.lines[k].strip()!="// None." for k in rows if k>j):
                    yield source.line(j,"副标题下缺少说明正文。")
                break


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
