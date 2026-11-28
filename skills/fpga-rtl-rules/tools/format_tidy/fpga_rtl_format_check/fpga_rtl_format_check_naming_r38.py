# -*- coding: utf-8 -*-
"""用途：检查 R38 前缀分层和次序，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run


RULE_ID = "R38"
TITLE = "前缀分层和次序"
CATEGORY = "naming"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from source.find(r"\b(?:i_|o_|io_)(?:s_axi_|m_axi_|s_axis_|m_axis_)\w+\b","已有协议完整前缀前不应叠加离散方向前缀。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
