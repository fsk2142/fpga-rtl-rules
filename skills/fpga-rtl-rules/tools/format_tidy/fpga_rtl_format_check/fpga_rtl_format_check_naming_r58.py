# -*- coding: utf-8 -*-
"""用途：检查 R58 枚举项和状态常量按所属状态机成族，输出可定位的源码诊断。"""

from collections import Counter
import re

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_check_construct_f1 import case_ranges, state_symbols


RULE_ID = "R58"
TITLE = "枚举项和状态常量按所属状态机成族"
CATEGORY = "naming"
COVERAGE = "partial"


def check(source):
    """检查有 case 选择器和状态写入证据的成员集合。"""
    for i, unit in enumerate(source.units):
        base = unit.start()
        end = source.units[i + 1].start() if i + 1 < len(source.units) else len(source.code)
        code = source.code[base:end]
        states = state_symbols(code)
        visited = set()
        for _, body, _, selector in case_ranges(code):
            members = states.get(selector, set())
            family = frozenset(members)
            if len(members) < 2 or family in visited:
                continue
            names = "|".join(re.escape(name) for name in sorted(members))
            if not re.search(rf"\b{re.escape(selector)}\s*(?:<=|=(?!=))\s*(?:{names})\s*;", code):
                continue
            visited.add(family)
            prefixes = {name: name.partition("_")[0] if "_" in name else "" for name in sorted(members)}
            counts = Counter(prefixes.values())
            if len(counts) < 2:
                continue
            majority, count = counts.most_common(1)[0]
            if majority and count * 2 > len(members):
                for name, prefix in prefixes.items():
                    if prefix != majority:
                        member = re.search(rf"\b{re.escape(name)}\b", code)
                        yield Finding(base + member.start(), base + member.end(),
                                      f"{selector} 的状态成员 {name} 与同组 {majority}_ 前缀不一致。", "review", None)
            else:
                families = "、".join(f"{prefix}_" if prefix else "无前缀" for prefix in sorted(counts))
                yield Finding(base + body - 1, base + body,
                              f"{selector} 的状态成员混用 {families}，请结合角色核对族名。", "review", None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
