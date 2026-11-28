# -*- coding: utf-8 -*-
"""用途：统一 R02 的行尾，并保留文件末尾恰好一个 LF。"""

import re

from fpga_rtl_format_cleanup_common import BOM, decode


RULE_ID = "R02"
TITLE = "行尾统一 LF"
CATEGORY = "layout"


def fix(raw, ext=".sv"):
    text = decode(raw)
    if not text:
        return raw
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    tail = re.search(r"\n(?:[ \t]*\n)*\Z", text)
    last = text[:tail.start()] if tail else text
    if last.rstrip(" \t").endswith("\\"):
        return raw
    return (BOM if raw.startswith(BOM) else b"") + (last + "\n").encode("utf-8")

