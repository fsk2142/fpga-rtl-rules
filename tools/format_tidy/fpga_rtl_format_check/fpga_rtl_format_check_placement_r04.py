# -*- coding: utf-8 -*-
"""用途：检查 R04 文件尾指令，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import epilogue


RULE_ID = "R04"
TITLE = "文件尾指令"
CATEGORY = "placement"
COVERAGE = "partial"
COMPLETE_UNIT = True


def check(source):
    """读取共享源码视图并逐条报告。"""
    end, tail = epilogue(source)
    if end is not None:
        if [(x[1],x[2]) for x in tail] != [("resetall",""),("default_nettype","wire")]:
            yield source.line(end, "最后一个编译单元后缺少标准指令恢复序列。")
        elif tail[0][0] != end+2 or tail[1][0] != tail[0][0]+1:
            yield source.line(tail[0][0], "文件尾恢复序列与结束行应间隔一个空行，指令间相邻。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
