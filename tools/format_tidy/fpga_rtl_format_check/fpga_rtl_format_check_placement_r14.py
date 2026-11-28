# -*- coding: utf-8 -*-
"""用途：检查 R14 接口功能组，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import pending


RULE_ID = "R14"
TITLE = "接口功能组"
CATEGORY = "placement"
COVERAGE = "candidate"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from pending(source,r"\b(?:s_axis_|m_axis_|s_axi_|m_axi_|rgmii_|mdio_)\w+","需核对实际协议握手和功能组，名称只能识别候选。", advisory=True)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
