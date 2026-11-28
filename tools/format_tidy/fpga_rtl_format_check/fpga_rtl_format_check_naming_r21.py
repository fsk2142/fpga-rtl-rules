# -*- coding: utf-8 -*-
"""用途：检查 R21 主单元命名，输出可定位的源码诊断。"""

from pathlib import Path
from fpga_rtl_format_common import Finding, run


RULE_ID = "R21"
TITLE = "主单元命名"
CATEGORY = "naming"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    if source.units and source.filename and source.units[0][1] != Path(source.filename).stem:
        match = source.units[0]
        yield Finding(*match.span(1), "主编译单元名应与文件基本名一致。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
