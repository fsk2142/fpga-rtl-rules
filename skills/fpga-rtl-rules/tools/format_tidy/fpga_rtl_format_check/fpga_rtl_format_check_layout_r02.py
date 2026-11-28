# -*- coding: utf-8 -*-
"""用途：检查 R02 文件末尾，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "R02"
TITLE = "文件末尾"
CATEGORY = "layout"
COVERAGE = "direct"

NON_LF = re.compile(r"\r\n|\r")
TRAILING_LINES = re.compile(r"(?:\r\n|[\r\n])(?:[ \t]*(?:\r\n|[\r\n]))*\Z")


def check(source):
    """定位首个非 LF 换行及独立的文件尾空行问题。"""
    endings = NON_LF.finditer(source.text)
    first = next(endings, None)
    if first:
        count = 1 + sum(1 for _ in endings)
        yield Finding(*first.span(), f"全文应统一使用 LF。发现 {count} 处非 LF 换行，定位首处。")
    if not source.text:
        return
    tail = TRAILING_LINES.search(source.text)
    if tail is None:
        end = len(source.text)
        yield Finding(end, end, "文件末尾须有一个 LF。")
    else:
        endings = list(re.finditer(r"\r\n|[\r\n]", tail[0]))
        if len(endings) > 1:
            start = tail.start() + endings[0].end()
            yield Finding(start, tail.end(), "文件末尾有多余空行，应只保留一个 LF。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
