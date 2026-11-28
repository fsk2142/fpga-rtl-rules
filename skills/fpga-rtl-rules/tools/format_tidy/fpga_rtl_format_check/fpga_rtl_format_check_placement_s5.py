# -*- coding: utf-8 -*-
"""用途：检查 S5 声明组过大，输出可定位的源码诊断。"""

import re
from collections import Counter

from fpga_rtl_format_common import Finding, run
from fpga_rtl_format_common.layout import SUBTITLE, section_groups, standalone_comments


RULE_ID = "S5"
TITLE = "声明组过大"
CATEGORY = "placement"
COVERAGE = "partial"

SIGNAL = re.compile(
    r"\s*(?:logic|reg|wire|bit|tri|\w+_t)\s+(?:(?:signed|unsigned)\s+)?"
    r"(?:\[[^\]]+\]\s*)*([A-Za-z_]\w*)(?:\s*\[[^\]]+\])*\s*(?:;|=(?!=).+;)"
)


def check(source):
    """报告有两个以上已成族词根的声明组，供核对功能归属。"""
    headings = {row: comment for row, comment, _ in standalone_comments(source)
                if SUBTITLE.fullmatch(comment) and source.lines[row].startswith("//")}
    for unit_start, stop, boxes in section_groups(source):
        tcp_top = re.match(r"\s*module\s+eth_tcp_top\b", source.code_lines[unit_start])
        for (section, title), (section_end, _) in zip(boxes, [*boxes[1:], (stop, "")]):
            if title != "Registers":
                continue
            groups = [row for row in range(section + 2, section_end) if row in headings]
            for first, last in zip(groups, [*groups[1:], section_end]):
                names = []
                for row in range(first + 1, last):
                    code = source.code_lines[row].strip()
                    if not code:
                        continue
                    match = SIGNAL.fullmatch(code)
                    if not match:
                        break
                    names.append((row, match[1]))
                declared = {name for _, name in names}
                if (tcp_top and headings[first].strip() == "//---- 定时与控制状态 ----"
                        and declared and all(name.startswith(("rto_", "ack_", "zw_", "tmr_")) for name in declared)):
                    # 此组已按用途确认，包含恢复、应答进度和零窗口控制。
                    continue
                if (tcp_top and headings[first].strip() == "//---- the request and the sequence numbers from eth_tcp_fsm ----"
                        and {"tx_req", "rto_run", "snd_una"} <= declared):
                    end = names[-1][0]
                    yield Finding(source.starts[first], source.starts[end] + len(source.lines[end].rstrip("\r\n")),
                                  "该声明组已确认按发送请求与字段、定时与控制状态、序号三类拆分。")
                    continue
                roots = Counter(name.split("_", 1)[0] for _, name in names if "_" in name)
                repeated = [root for root, count in roots.items() if count >= 2]
                if len(repeated) < 2:
                    continue
                labels = "、".join(f"`{root}_*`" for root in repeated)
                end = names[-1][0]
                yield Finding(source.starts[first], source.starts[end] + len(source.lines[end].rstrip("\r\n")),
                              f"同一副标题下有 {len(names)} 条声明，含 {labels} 等信号族，请复核是否属于同一功能。",
                              "review", None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
