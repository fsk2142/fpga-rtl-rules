# -*- coding: utf-8 -*-
"""用途：检查 K1 可疑穿透 net，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import pending


RULE_ID = "K1"
TITLE = "可疑穿透 net"
CATEGORY = "construct"
COVERAGE = "candidate"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from pending(source,r"^\s*assign\s+o_\w+\s*=\s*\w+\s*;","需解析候选中间网的读写点、实例绑定及外部约束。", advisory=True)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
