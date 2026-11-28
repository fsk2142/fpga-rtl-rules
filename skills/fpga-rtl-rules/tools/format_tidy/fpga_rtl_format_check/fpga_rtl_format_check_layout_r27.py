# -*- coding: utf-8 -*-
"""用途：检查 R27 具名连接项的留白和逗号，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import Finding, run


RULE_ID = "R27"
TITLE = "具名连接项的留白和逗号"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    for m in re.finditer(r"^[ \t]*\.([A-Za-z_]\w*)[ \t]*(\()([^\r\n()]*)\)([ \t]*),?",source.code,re.M):
        raw = source.text[m.start(3):m.end(3)]
        if m.end(1)==m.start(2) or (raw.strip() and (not raw[0].isspace() or not raw[-1].isspace())) or m[4] and source.text[m.end(4):m.end(4)+1]==",":
            yield Finding(*m.span(),"竖排具名连接应采用 .name ( expr ), 的留白。")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
