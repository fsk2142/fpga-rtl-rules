# -*- coding: utf-8 -*-
"""用途：检查 R52 语法闭合关键字的列位与独立行，输出可定位的源码诊断。"""

import re
from fpga_rtl_format_common import run


RULE_ID = "R52"
TITLE = "语法闭合关键字的列位与独立行"
CATEGORY = "layout"
COVERAGE = "partial"


def check(source):
    """读取共享源码视图并逐条报告。"""
    stack=[]
    pairs={"endcase":"case","endgenerate":"generate","endtask":"task","endfunction":"function"}
    for i,line in enumerate(source.code_lines):
        m=re.match(r"([ \t]*)(?:(?:unique0?|priority)\s+)?(case[xz]?|generate|task|function|endcase|endgenerate|endtask|endfunction)\b",line)
        if not m:
            continue
        key=m[2]
        if key in pairs:
            if not stack or stack[-1][0]!=pairs[key]:
                yield source.uncertain("闭合节点无法配对。",source.starts[i])
                return
            _,col=stack.pop()
            if len(m[1].expandtabs(4))!=col:
                yield source.line(i,f"闭合关键字须与打开行对齐到第 {col+1} 列。")
        else:
            stack.append(("case" if key.startswith("case") else key,len(m[1].expandtabs(4))))


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
