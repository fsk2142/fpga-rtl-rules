# -*- coding: utf-8 -*-
"""用途：检查 R26 参数覆盖与端口连接分表，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import instance_lists


RULE_ID = "R26"
TITLE = "参数覆盖与端口连接分表"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for start,_,_,items in instance_lists(source):
        seen=set()
        for a,b in items:
            m=re.search(r"\S",source.code[a:b])
            if not m:
                continue
            line=source.point(a+m.start())["line"]
            if line in seen:
                yield Finding(a+m.start(),b,"一个普通多项连接面板每行只开始一项。")
            seen.add(line)
        if source.point(start)["line"] in seen and len(seen)>1:
            yield Finding(start,start+1,"多行面板的首项应另起一行。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
