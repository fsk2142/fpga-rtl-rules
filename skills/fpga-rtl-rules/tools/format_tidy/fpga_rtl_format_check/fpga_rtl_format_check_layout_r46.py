# -*- coding: utf-8 -*-
"""用途：检查 R46 声明属性的留白与附着，输出可定位的源码诊断。"""

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import attribute_spans


RULE_ID = "R46"
TITLE = "声明属性的留白与附着"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for attribute in attribute_spans(source):
        body = source.text[attribute.start() + 2:attribute.end() - 2]
        if body[:len(body) - len(body.lstrip())] != " " or body[len(body.rstrip()):] != " ":
            yield Finding(*attribute.span(), "声明属性两端内侧各留一空格。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
