# -*- coding: utf-8 -*-
"""用途：R61 修改器 —— 去掉 UTF-8 BOM。

一条规则一个文件，与检查侧 `fpga_rtl_format_check_layout_r61.py` 同名同号。

BOM 是文件头三个字节 `EF BB BF`。它与"文件编码是否为 UTF-8"无关 ——
UTF-8 无 BOM 才是本项目的口径。BOM 本身会被某些编辑器/工具当成内容，
最典型的后果是 Vivado 的文件头解析把首行当成非注释。

只去掉**开头**那一个 BOM。文件中间出现 `EF BB BF` 是内容，删了就是改代码。
"""

from fpga_rtl_format_cleanup_common import BOM, decode


RULE_ID = "R61"
TITLE = "去 UTF-8 BOM"
CATEGORY = "layout"


def fix(raw, ext=".sv"):
    """去掉开头的 BOM。没有就原样返回 —— 这条是幂等的。"""
    return raw[len(BOM):] if raw.startswith(BOM) and decode(raw) is not None else raw
