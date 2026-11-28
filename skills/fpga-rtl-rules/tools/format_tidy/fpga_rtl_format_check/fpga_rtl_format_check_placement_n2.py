# -*- coding: utf-8 -*-
"""用途：检查 N2 合法段名，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import section_groups, section_orders


RULE_ID = "N2"
TITLE = "合法段名"
CATEGORY = "placement"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    orders = section_orders(source)
    for start, _, boxes in section_groups(source):
        for line, name in boxes:
            if name not in orders[start]:
                yield source.line(line, f"工程段框未登记：{name}。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
