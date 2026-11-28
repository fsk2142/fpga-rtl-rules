# -*- coding: utf-8 -*-
"""用途：共享修改器发现、规则派发与源码区间编辑。"""

from __future__ import annotations

import importlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))          # .../fpga_rtl_format_cleanup_common
PKG = os.path.dirname(HERE)                                # .../fpga_rtl_format_cleanup
HOME = os.path.dirname(PKG)                                # .../format_tidy
CHECK_DIR = os.path.join(HOME, "fpga_rtl_format_check")

# 检查侧的公共层在本包的上一层目录里，按需加进 sys.path 一次。
# 这里刻意不复制一份 Source / Finding —— 两份实现一旦分叉，
# "修改器改完能被检查器复核"这条前提就没了。
if CHECK_DIR not in sys.path:
    sys.path.insert(0, CHECK_DIR)

from fpga_rtl_format_common import Source, inspect, load_rules  # noqa: E402,F401

BOM = b"\xef\xbb\xbf"

def decode(raw):
    """按 UTF-8 解码；失败返回 None。

    编码不对该由 R01 报，不该由修改器猜 —— 猜错会把整个文件写坏。
    """
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return None


def apply_edits(source, edits):
    """以源码坐标编辑，原样保留未触及的编码与行尾。"""
    if source.encoding_error is not None or not edits:
        return source.raw
    text = source.text
    for start, end, replacement in sorted(edits, reverse=True):
        text = text[:start] + replacement + text[end:]
    return source.raw[:source.bom] + text.encode("utf-8")


def load_fixers():
    r"""按文件名发现修改器模块，返回 {规则号: module}。

    文件名正则与检查侧 `load_rules()` 完全同构，只是前缀不同：
        fpga_rtl_format_cleanup_(layout|naming|placement|construct|review|other)_[a-z]\d+[a-z]?

    文档串必须写成 raw 字符串（前缀 r）：里面那个 \d 在普通字符串里会被当成
    非法转义，Python 3.12+ 的 SyntaxWarning 会直指这一行，而它其实写得没错。
    """
    found = {}
    for name in sorted(os.listdir(PKG)):
        if not name.endswith(".py"):
            continue
        if not re.fullmatch(
                r"fpga_rtl_format_cleanup_"
                r"(layout|naming|placement|construct|review|other)_[a-z]\d+[a-z]?",
                name[:-3]):
            continue
        module = importlib.import_module(name[:-3])
        if module.RULE_ID in found:
            raise ValueError("修改器编号重复：%s" % module.RULE_ID)
        found[module.RULE_ID] = module
    return found


def fix(raw, rule_id, ext=".sv"):
    """按规则 ID 修一份字节内容。没有修改器的规则抛 KeyError。"""
    module = load_fixers()[rule_id]
    return module.fix(raw, ext)
