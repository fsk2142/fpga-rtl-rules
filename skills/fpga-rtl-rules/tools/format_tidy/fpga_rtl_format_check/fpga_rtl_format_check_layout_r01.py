# -*- coding: utf-8 -*-
"""用途：检查 R01 编码，输出可定位的源码诊断。"""

from fpga_rtl_format_common import Finding, run


RULE_ID = "R01"
TITLE = "编码"
CATEGORY = "layout"
COVERAGE = "direct"


def check(source):
    """读取共享源码视图并逐条报告。"""
    if source.encoding_error is not None:
        offset = len(source.raw[:source.encoding_error].decode("utf-8-sig", errors="replace"))
        yield Finding(offset, offset, "源码含无法按 UTF-8 解码的字节。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
