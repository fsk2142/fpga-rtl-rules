# -*- coding: utf-8 -*-
"""用途：检查 R36 通用名称优先，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_check_layout_r59 import ASSIGN


RULE_ID = "R36"
TITLE = "通用名称优先"
CATEGORY = "naming"
COVERAGE = "partial"


def check(source):
    """只报告与协议有效位直接相连的可疑词形。"""
    for item in ASSIGN.finditer(source.code):
        left = re.fullmatch(r"[ \t]*assign\s+(\w+_(?:data_ok|data_enable))\s*", item[0][:item.start(1)-item.start()])
        right = re.fullmatch(r"\s*(\w+_tvalid)\s*", item[2])
        if left and right:
            start = item.start() + left.start(1)
            yield Finding(start, start + len(left[1]), f"{left[1]} 直接连接 {right[1]}，请复核是否应使用有效标记的名称。", "review", None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
