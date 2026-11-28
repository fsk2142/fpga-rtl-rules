# -*- coding: utf-8 -*-
"""用途：检查 N4 段重复，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import section_groups


RULE_ID = "N4"
TITLE = "段重复"
CATEGORY = "placement"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    for _, _, boxes in section_groups(source):
        seen = set()
        for line, name in boxes:
            if name in seen:
                yield source.line(line, f"同一编译单元重复出现段框 {name}。")
            seen.add(name)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
