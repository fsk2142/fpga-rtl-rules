# -*- coding: utf-8 -*-
"""用途：检查 R55 握手、动作和结果使用各自的角色词，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import pending


RULE_ID = "R55"
TITLE = "握手、动作和结果使用各自的角色词"
CATEGORY = "naming"
COVERAGE = "candidate"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from pending(source,r"\b\w+_(?:req|ack|ready|valid|busy|done|fire)\b","握手和动作词需结合驱动及消费点判定。", advisory=True)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
