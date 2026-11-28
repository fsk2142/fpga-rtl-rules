# -*- coding: utf-8 -*-
"""用途：检查 N3 段序，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import section_groups, section_orders


RULE_ID = "N3"
TITLE = "段序"
CATEGORY = "placement"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    orders = section_orders(source)
    for start, _, boxes in section_groups(source):
        order = orders[start]
        last = -1
        seen = set()
        for line, name in boxes:
            if name in order and name not in seen:
                idx = order.index(name)
                if idx < last:
                    yield source.line(line, f"段框 {name} 出现顺序不符。")
                last = max(last, idx)
                seen.add(name)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
