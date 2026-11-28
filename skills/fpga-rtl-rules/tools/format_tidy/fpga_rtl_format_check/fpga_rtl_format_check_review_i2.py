# -*- coding: utf-8 -*-
"""用途：检查 I2 Other 段，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "I2"
TITLE = "Other 段"
CATEGORY = "review"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for i, name in source.boxes:
        if name=="Other":
            yield source.line(i,"此处开始为 Other 段，可结合段归属规则复核。","info",None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
