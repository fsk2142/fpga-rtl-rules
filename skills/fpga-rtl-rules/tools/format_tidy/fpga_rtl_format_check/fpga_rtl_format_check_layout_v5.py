# -*- coding: utf-8 -*-
"""用途：检查 V5 副标题外形，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import SUBTITLE, standalone_comments, subtitle_shape


RULE_ID = "V5"
TITLE = "副标题外形"
CATEGORY = "layout"
COVERAGE = "partial"


def malformed_subtitles(source):
    """返回经词法识别、且位于文件头之外的畸形副标题。"""
    for i, value, match in standalone_comments(source):
        if match.start() >= source.header_limit and not SUBTITLE.fullmatch(value):
            if shape := subtitle_shape(value):
                yield i, shape, match


def check(source):
    """读取共享源码视图并逐条报告。"""
    for i, _, _ in malformed_subtitles(source):
        yield source.line(i, "副标题应写成 //---- 标题 ----。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
