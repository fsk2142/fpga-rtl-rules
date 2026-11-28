# -*- coding: utf-8 -*-
"""用途：检查 R62 功能注释语种，输出可定位的源码诊断。

工程要求 RTL 的功能描述注释为中文（含 `//---- 副标题 ----`），但明确保留三类英文：
  * 文件注释头（`// File Name` / `// Author` 那一块）
  * 十大功能框的 `//====` 边线与标题行（`//    Types    //`）
  * 框内占位 `// None.`

判定「是英文散文」用词数而不是「有没有中文」：只看有无中文会把上述三类全部算成违规，
得到一个无法施工的数字。要求至少两个以字母开头的词才算句子，单个词（如框标题
`//    Combinational Logic    //` 之外的 `//    Types    //`）不算，避免误伤框标题。
"""

import re

from fpga_rtl_format_common import run


RULE_ID = "R62"
TITLE = "功能注释语种"
CATEGORY = "layout"
COVERAGE = "partial"

CJK = re.compile(r"[\u3000-\u303f\u4e00-\u9fff\uff00-\uffef]")
WORD = re.compile(r"[A-Za-z]{2,}")
# 整行只有分隔符的 banner 边线
BANNER = re.compile(r"^[\s=\-*#/]*$")
# 框内占位
PLACEHOLDER = re.compile(r"^(?:none|nil|n/?a)\.?$", re.I)
# 工具指令，不是注释散文。`// synthesis translate_off` 之类对综合器有语义，
# 翻译它等于改设计行为，必须原样保留。
PRAGMA = re.compile(
    r"^(?:synthesis|synopsys|pragma|translate_off|translate_on|verilator|"
    r"xsim|vcs|modelsim|questasim|cadence|xilinx|altera)\b", re.I)
# 代码示意：注释正文本身就是公式、拼接表或位域图，例如
#     //   [63:32] wrote_cnt   [31:0] sent_cnt
#     //   src_meta_ready[slot] = (ipv4 state == TX_IDLE) && sel_valid
#     //   in140 = status    {rdata_valid, idle, autoinc_on, rejected}
# 保留能辨认出位选、拼接或赋值的代码示意。普通括号并不足以豁免散文。
SCHEMATIC = re.compile(
    r"^[\w$]+(?:\[[^\]\r\n]+\])?[ \t]*=(?!=)|\b[\w$]+\[[^\]\s]+\]"
    r"|\[\d+[ \t]*:[ \t]*\d+\]|\{[ \t]*[\w$]+[ \t]*,")
WIRE = re.compile(r"\+[-=]{2,}|[-=]{2,}[+|^]|\|[-=]{2,}|\+[-=]>")
ARROW = re.compile(r"<[-=]{2,}|[-=]{2,}>")
SIGNAL = re.compile(r"\b\w+_\w+\b")
VERTICAL = re.compile(r"(?:^|[ \t]{2,})[|^v](?=[ \t]|$)")
LABEL = re.compile(r"[\w$*()/.\[\]:+-]+(?:[ \t]+[\w$*()/.\[\]:+-]+){0,2}")
COLUMN = re.compile(r"\S(?:\S|[ \t]{1,2}(?=\S))*")


def _content(text):
    """剥掉注释标记，保留图形用的对齐空白。"""
    text = text.lstrip()
    if text.startswith("//"):
        return text[2:].rstrip()
    if text.startswith("/*"):
        text = text[2:]
    elif text.startswith("*") and not text.startswith("*/"):
        text = text[1:]
    return text.rstrip().removesuffix("*/").rstrip()


def _body(text):
    return _content(text).strip()


FIELD = re.compile(r"^(?:File Name|Module Name|Created Date|Updated Date|Version|Author|Copyright|Open Source)\s*:")


def header_rows(source):
    """只保护含字段的真实头框，不能吞掉框后的模块功能说明。"""
    borders = [row for row, line in enumerate(source.lines)
               if source.starts[row] < source.header_limit and BANNER.fullmatch(_body(line)) and "=" in line]
    protected = set()
    for start, end in zip(borders, borders[1:]):
        if any(FIELD.match(_body(line)) for line in source.lines[start + 1:end]):
            protected.update(range(start, end + 1))
    return protected


def diagram_rows(comments):
    """从实际连线向相邻的对齐标签延伸，遇到空行或正文停止。"""
    geometry = set()
    for row, content in comments.items():
        text = content.strip()
        if WIRE.search(text) or (ARROW.search(text) and SIGNAL.search(text)):
            geometry.add(row)

    protected = set(geometry)
    for anchor in sorted(geometry):
        line = comments[anchor]
        alignment = [len(line) - len(line.lstrip()), *(match.start() for match in re.finditer(r"\+", line))]
        for step in (-1, 1):
            row = anchor + step
            while row in comments and row not in protected:
                content = comments[row]
                text = content.strip()
                columns = list(COLUMN.finditer(content))
                label = (columns[0].start() >= 2 and not text.endswith((".", "!", "?"))
                         and all(LABEL.fullmatch(column[0])
                                 and (SIGNAL.fullmatch(column[0])
                                      or any(abs(column.start() - pos) <= 2 for pos in alignment))
                                 for column in columns))
                if not (label or VERTICAL.search(text)):
                    break
                protected.add(row)
                row += step
    return protected


def check(source):
    """读取共享源码视图并逐条报告。"""
    # 十大功能框：三条一组的边线+标题，整组跳过
    box_lines = set()
    for index, _label in source.boxes:
        box_lines.update((index - 1, index, index + 1))

    fields = header_rows(source)
    comments = [(source.point(comment.start())["line"] - 1 + offset,
                 comment.start(), _content(part))
                for comment in source.comments
                for offset, part in enumerate(re.split(r"\r\n|\r|\n", comment.group()))]
    diagrams = diagram_rows({row: content for row, _, content in comments
                            if content and row not in fields and row not in box_lines
                            and not source.code_lines[row].strip()})
    reported = set()
    for line_index, start, content in comments:
        if line_index in reported or line_index in box_lines or line_index in diagrams:
            continue
        text = content.strip()
        if line_index in fields or (start < source.header_limit and FIELD.match(text)):
            continue
        if not text or BANNER.match(text) or PLACEHOLDER.match(text) or PRAGMA.match(text):
            continue
        if CJK.search(text) or SCHEMATIC.search(text):
            continue
        if len(WORD.findall(text)) < 2:
            continue
        reported.add(line_index)
        yield source.line(line_index, "功能注释为英文；要求中文（注释头与十大功能框除外）。",
                          level="serious")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
