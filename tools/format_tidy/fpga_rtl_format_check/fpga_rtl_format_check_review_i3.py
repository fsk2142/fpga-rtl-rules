# -*- coding: utf-8 -*-
"""用途：检查 I3 总行数，输出可定位的源码诊断。"""

from fpga_rtl_format_common import Finding, run


RULE_ID = "I3"
TITLE = "总行数"
CATEGORY = "review"
COVERAGE = "direct"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield Finding(0,0,f"物理行数：{len(source.lines)}。","info",None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
