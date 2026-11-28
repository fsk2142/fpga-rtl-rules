# -*- coding: utf-8 -*-
"""用途：检查 R22 框后间隔，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import section_groups


RULE_ID = "R22"
TITLE = "框后间隔"
CATEGORY = "placement"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    for _, _, boxes in section_groups(source):
        for line, _ in boxes:
            if line+2<len(source.lines) and not source.lines[line+2].strip():
                yield source.line(line+2, "段框末线与正文之间不留空行。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
