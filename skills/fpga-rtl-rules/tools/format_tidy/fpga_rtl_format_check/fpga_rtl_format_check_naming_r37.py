# -*- coding: utf-8 -*-
"""用途：检查 R37 高频缩写白名单与语义检查，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_check_naming_v22 import DECLARATION


RULE_ID = "R37"
TITLE = "高频缩写白名单与语义检查"
CATEGORY = "naming"
COVERAGE = "partial"


def check(source):
    """定位词表中的已知旧缩写，并附同族完整词的证据。"""
    names = list(DECLARATION.finditer(source.code))
    existing = {declaration["name"] for declaration in names}
    for declaration in names:
        name = declaration["name"]
        for old, new in (("lk", "lookup"), ("br", "bridge")):
            expanded = re.sub(rf"(^|_){old}(?=_)", rf"\g<1>{new}", name)
            if expanded != name and expanded in existing:
                yield Finding(*declaration.span("name"),
                              f"{name} 与 {expanded} 并存，请核对是否为同一功能词的缩写。", "review", None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
