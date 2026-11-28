# -*- coding: utf-8 -*-
"""用途：检查 R57 参数说明标明已知单位和边界，输出可定位的源码诊断。"""

import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_check_layout_r06 import PARAMETER, parameter_field


RULE_ID = "R57"
TITLE = "参数说明标明已知单位和边界"
CATEGORY = "review"
COVERAGE = "partial"

UNITS = {
    "BYTES": ("字节", r"字节|\bbytes?\b"),
    "BITS": ("位", r"比特|位数|位宽|单位为位|\d+[ \t]*位|\bbits?\b"),
    "HZ": ("Hz", r"赫兹|\bHz\b"),
    "CYCLES": ("周期", r"周期|时钟拍|\bcycles?\b"),
}
NAMED_UNIT = re.compile(r"\b[A-Z][A-Z0-9_]*_(?:BYTES|BITS|HZ|CYCLES)\b")
CJK_JOIN = re.compile(r"(?<=[\u3400-\u9fff])\n(?=[\u3400-\u9fff])")


def check(source):
    """只检查参数声明本身，查找该行或紧邻参数组的单位说明。"""
    comments = {}
    for region in source.regions:
        if region[0].startswith("//"):
            row = source.point(region.start())["line"] - 1
            comments[row] = region[0][2:].strip()
    notes = []
    direct = False
    for row, line in enumerate(source.code_lines):
        comment = comments.get(row, "")
        if not line.strip():
            if comment and not comment.startswith(("----", "====")):
                if not direct:
                    notes.clear()
                notes.append(comment)
                direct = True
            else:
                notes.clear()
                direct = False
            continue
        prefix = PARAMETER.match(line)
        field = parameter_field(line, prefix) if prefix else None
        if not field:
            notes.clear()
            direct = False
            continue
        _, start, end, _ = field
        name = line[start:end]
        suffix = name.rsplit("_", 1)[-1]
        if suffix in UNITS and "_" in name:
            display, unit = UNITS[suffix]
            paragraph = CJK_JOIN.sub("", "\n".join(notes)).replace("\n", " ")
            clauses = re.split(r"[。；;]", paragraph)
            named = any(NAMED_UNIT.search(note) for note in clauses)
            matching = [note for note in clauses if name in NAMED_UNIT.findall(note)
                        or (direct and not named)]
            if not any(re.search(unit, note, re.I) for note in [comment, *matching]):
                base = source.starts[row]
                yield Finding(base + start, base + end,
                              f"{name} 的邻近说明未标明可核对的单位（{display}），请结合用途补充。", "review", None)
        direct = False


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
