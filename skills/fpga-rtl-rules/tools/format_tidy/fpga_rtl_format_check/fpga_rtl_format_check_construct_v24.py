# -*- coding: utf-8 -*-
"""用途：检查 V24 复位分支独立，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import pending


RULE_ID = "V24"
TITLE = "复位分支独立"
CATEGORY = "construct"
COVERAGE = "candidate"

NON_RESET_SUFFIX = (
    r"(?:done|en|enable|cnt|count|ok|req|rdy|ready|flag|cyc|wait|busy|ack|"
    r"cfg|mode|mask|state|status|pend|pending|hold|timer|tmo|timeout|cmd|pulse)"
)
RESET_SIGNAL = (
    rf"\b(?:[A-Za-z0-9_]*_)?[asn]?rst"
    rf"(?!(?:_{NON_RESET_SUFFIX}(?:_[A-Za-z0-9_]*)?|_rel[A-Za-z0-9_]*)\b)\w*\b"
)
PATTERN = rf"\bif\s*\([^\r\n]*{RESET_SIGNAL}[^\r\n]*\|\|"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from pending(source, PATTERN, "复位与业务条件是否在同层并列需核对实际绑定。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
