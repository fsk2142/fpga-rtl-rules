# -*- coding: utf-8 -*-
"""用途：检查 R35 同一功能采用共同词根，输出可定位的源码诊断。"""

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import pending
from fpga_rtl_format_check_layout_r06 import PARAMETER, parameter_field


RULE_ID = "R35"
TITLE = "同一功能采用共同词根"
CATEGORY = "naming"
COVERAGE = "partial"


def check(source):
    """检查已确认的重试词根，其他信号家族保留语义复核。"""
    for row, raw in enumerate(source.code_lines):
        line = raw.rstrip("\r\n")
        prefix = PARAMETER.match(line)
        if not prefix or prefix[0].strip() != "localparam" or not (field := parameter_field(line, prefix)):
            continue
        _, start, end, _ = field
        name = line[start:end]
        preferred = "_".join({"RTRY": "RETRY", "rtry": "retry"}.get(word, word) for word in name.split("_"))
        if name != preferred:
            base = source.starts[row]
            yield Finding(base + start, base + end, f"重试参数族统一使用 RETRY 词根，{name} 应写为 {preferred}。")
    yield from pending(source, r"\b\w+_(?:req|ack|valid|ready|tvalid|tready)\b",
                       "需依据握手、绑定和同组用途确认家族成员。", advisory=True)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
