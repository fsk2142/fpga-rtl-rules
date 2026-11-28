# -*- coding: utf-8 -*-
"""用途：检查 N1 必需段齐全，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import SECTIONS, section_groups


RULE_ID = "N1"
TITLE = "必需段齐全"
CATEGORY = "placement"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    for start, _, boxes in section_groups(source):
        missing = [label for label in SECTIONS if label not in {name for _, name in boxes}]
        if missing:
            yield source.line(start, "缺少必需段框：" + "、".join(missing))


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
