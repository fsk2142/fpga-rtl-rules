# -*- coding: utf-8 -*-
"""用途：检查 V19 语句段归属，输出可定位的源码诊断。"""

from fpga_rtl_format_common import run
from fpga_rtl_format_common.layout import wrong_section


RULE_ID = "V19"
TITLE = "语句段归属"
CATEGORY = "placement"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    yield from wrong_section(source,r"always_ff\b",{"Sequential Logic"},"直属时序过程应归入 Sequential Logic。")
    yield from wrong_section(source,r"always_comb\b",{"Combinational Logic"},"直属组合过程应归入 Combinational Logic。")
    yield from wrong_section(source,r"function\b",{"Functions Module"},"直属函数应归入 Functions Module。")
    yield from wrong_section(source,r"task\b",{"Task Module"},"直属任务应归入 Task Module。")
    yield from wrong_section(source,r"assign\b",{"Combinational Logic","Assertions","Other","Module Instantiation"},"连续赋值的段归属需核对。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
