# -*- coding: utf-8 -*-
"""用途：检查 R61 无 BOM，输出可定位的源码诊断。

为什么不把 CRLF 也放进来：R02 已经在查（`NON_LF = r"\r\n|\r"`，报首处并附总数），
重复实现只会让同一处问题在报告里出现两次，无法判断该修哪一条。所以本条只负责 BOM。

BOM 是真实缺口：R01 的口径是「保留已有 UTF-8 BOM 状态」，即 BOM 不被任何规则禁止；
而工程要求「统一 UTF-8」，统一就该只有一种形态——无 BOM。BOM 的实际危害是下游按行首列匹配
的工具（模块名、首行指令、正则锚定）会整体偏移三个字节，且不同编辑器对它的显示不一致。
"""

from fpga_rtl_format_common import Finding, run


RULE_ID = "R61"
TITLE = "无 BOM"
CATEGORY = "layout"
COVERAGE = "direct"


def check(source):
    """读取共享源码视图并逐条报告。"""
    if source.bom:
        yield Finding(0, 0, "源码以 UTF-8 BOM 开头；统一 UTF-8 要求无 BOM。", byte_range=(0, 3))


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
