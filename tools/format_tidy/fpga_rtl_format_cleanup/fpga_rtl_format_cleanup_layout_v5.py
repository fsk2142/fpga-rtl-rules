# -*- coding: utf-8 -*-
"""用途：按检查器识别的副标题区间补齐横线。"""

import re

from fpga_rtl_format_check_layout_v5 import malformed_subtitles, SUBTITLE_TAIL
from fpga_rtl_format_cleanup_common import Source, apply_edits


RULE_ID = "V5"
TITLE = "副标题外形"
CATEGORY = "layout"

PREFIX = re.compile(r"//[ \t]*-{2,}[ \t]+")


def fix(raw, ext=".sv"):
    source = Source(raw, ext)
    edits = []
    for _, value, match in malformed_subtitles(source):
        first, last = PREFIX.match(value).end(), SUBTITLE_TAIL.search(value).start()
        if title := value[first:last].strip():
            edits.append((*match.span(), f"//---- {title} ----"))
    return apply_edits(source, edits)

