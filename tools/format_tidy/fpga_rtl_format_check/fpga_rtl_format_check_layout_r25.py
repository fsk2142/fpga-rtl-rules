# -*- coding: utf-8 -*-
"""用途：检查 R25 begin、end、else 和块标签位置，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "R25"
TITLE = "begin、end、else 和块标签位置"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from source.find(r"\bbegin(?! : )[ \t]*:[ \t]*\w+","具名块应写作 begin : label。")
    yield from source.find(r"\bend[ \t]*\r?\n[ \t]*else[ \t]+(?:if\b|begin\b)","同一无注释分支的 end 与 else 应同行。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
