# -*- coding: utf-8 -*-
"""用途：检查 R59 跨行普通赋值的续行基准，输出可定位的源码诊断。

**本模块同时是"续行该落在哪一列"的唯一计算处。** 检查器、R63 的豁免判定、
以及修改器 `fix("R59")` 都调这里的 `targets()` —— 三处若各写一套判据，
"改完复核"就变成自己给自己判卷。

期望列的算法（全部由源码本身算出，不需要理解语义）：

    网格下限 = 基准列（从行首到 `=` 的字符数）向上取整到 4 的倍数

续行运算符（`?` `:` `&&` `||`）的前导空格只要**落在四空格网格上、且不小于该下限**即合规。
「层级越深越靠右、每深一级 +4」由此自然成立：下限是这一层的起点，往右按 4 递增。

2026-11-26 之前用的是「基准列 + 4 × 三目嵌套层 / 括号层数」这种绝对公式，
它会把「括号已跨行」和「运算符与基准列齐平」这两类正确写法各判错一次 ——
全库 218 条续行里误报 7 条，而这 7 条按上面两条判据全部成立。

R63 让出本模块管辖的行。普通分组圆括号后的直接换行由本规则报告。
函数调用括号内的参数续行由 R63 按四空格网格检查。
"""

import re
from bisect import bisect_right

from fpga_rtl_format_common import Finding, run


RULE_ID = "R59"
TITLE = "跨行普通赋值的续行基准"
CATEGORY = "layout"
COVERAGE = "partial"

ASSIGN = re.compile(
    r"^[ \t]*assign[ \t]+[A-Za-z_]\w*(?:[ \t]*\[[^\r\n\]]+\]|\.\w+)*[ \t]*(=)(?!=)([^;\x60]*);",
    re.M,
)
OPERATORS = re.compile(r"(?:[0-9][0-9_]*)?'[sS]?[bBoOdDhH][ \t]*[0-9a-fA-FxXzZ?_]+|::|&&|\|\||[(){}\[\]?:,]")


def targets(source, opening_breaks=None, grouped=None, bases=None):
    """返回 {行号(0 基): 期望前导空格数}，覆盖本规则管辖的全部续行。

    键是「续行开头那个记号所在的行」；值为该行应当的前导空格数。
    同一行被算两次且结果不同时不收录 —— 结构过于复杂的不猜。

    `bases`（可选 dict）会收 {行号: 等号所在列}，供调用方判断「基准列 + 4k」这一族。

    `grouped`（可选 dict）会收 {行号: 基准列}，标出**跨行分组括号内**的三目续行。
    这类行上一级括号把表达式的书写层级抬了一档，实际列只要满足
    「大于基准列且是 4 的倍数」就该放过 —— 用户 2026-11-26 的口径：
    括号里的三目「对比第一层级靠后一个缩进」即可，不必和逐级阶梯算式对齐。
    """
    directives = [region.start() for region in source.regions
                  if region.lastgroup == "directive"]
    found = {}
    clash = set()

    def record(row, expected):
        if row in found and found[row] != expected:
            clash.add(row)
        found[row] = expected

    for assignment in ASSIGN.finditer(source.code):
        directive = bisect_right(directives, assignment.start())
        if directive < len(directives) and directives[directive] < assignment.end():
            continue
        first_row = source.point(assignment.start(1))["line"] - 1
        base_column = len(source.code[assignment.start():assignment.start(1)].expandtabs(4))
        delimiters = []
        delimiter_rows = []
        ternaries = []
        candidates = []
        gaps = []
        for token in OPERATORS.finditer(source.code, assignment.start(2), assignment.end(2)):
            symbol = token[0]
            if symbol == "," and not delimiters:
                # 同语句带多个连续赋值时，每项有各自的等号列。
                candidates.clear()
                gaps.clear()
                break
            if symbol in {"(", "[", "{"}:
                preceding = source.code[assignment.start(2):token.start()].rstrip()[-1:]
                delimiter = "调用" if symbol == "(" and re.fullmatch(r"[\w$.'\])]", preceding) else symbol
                delimiters.append(delimiter)
                delimiter_rows.append(source.point(token.start())["line"] - 1)
                if opening_breaks is not None and symbol == "(" and all(item == "(" for item in delimiters):
                    row = source.point(token.start())["line"] - 1
                    next_row = row + 1
                    if (next_row < len(source.lines)
                        and not source.text[token.end():source.starts[next_row]].strip()
                        and source.starts[next_row] < assignment.end(2)):
                        operand = re.match(r"[ \t]*([(!~A-Za-z_$0-9])", source.code_lines[next_row])
                        if operand and not source.lines[next_row][:operand.start(1)].strip():
                            gaps.append((token.end(), source.starts[next_row] + operand.start(1)))
            elif symbol in {")", "]", "}", ","}:
                depth = len(delimiters)
                while ternaries and ternaries[-1][0] >= depth:
                    ternaries.pop()
                if symbol != "," and delimiters:
                    delimiters.pop()
                    delimiter_rows.pop()
            elif "[" not in delimiters and "{" not in delimiters:
                depth = len(delimiters)
                if symbol == "?" and (not depth or ternaries):
                    level = 0
                    if ternaries:
                        parent_depth, false_branch, parent_level = ternaries[-1]
                        # 同一语法层的假分支三目组成同级链，真分支或括号内的三目另起一层。
                        level = parent_level + (0 if false_branch and parent_depth == depth else 1)
                    row_here = source.point(token.start())["line"] - 1
                    candidates.append((row_here, token.start(),
                                       base_column + len(ternaries) * 4, base_column + level * 4))
                    # 跨行分组括号内的三目：书写层级已被括号抬高一档，
                    # 实际列只要 > 基准列且落在 4 的倍数上就算合规。
                    if grouped is not None and depth and delimiter_rows and delimiter_rows[-1] > first_row:
                        grouped[row_here] = base_column
                    ternaries.append((depth, False, level))
                elif symbol == ":":
                    while ternaries and ternaries[-1][:2] == (depth, True):
                        ternaries.pop()
                    if ternaries and ternaries[-1][:2] == (depth, False):
                        level = ternaries[-1][2]
                        ternaries[-1] = (depth, True, level)
                        row_here = source.point(token.start())["line"] - 1
                        candidates.append((row_here, token.start(),
                                           base_column + (len(ternaries) - 1) * 4, base_column + level * 4))
                        if (grouped is not None and depth and delimiter_rows
                                and delimiter_rows[-1] > first_row):
                            grouped[row_here] = base_column
                elif not ternaries and all(item == "(" for item in delimiters) and symbol in {"&&", "||"}:
                    expected = base_column + 4 * len(delimiters)
                    candidates.append((source.point(token.start())["line"] - 1,
                                       token.start(),
                                       expected, expected))

        if opening_breaks is not None:
            opening_breaks.extend(gaps)
        # 网格下限：基准列向上取整到 4 的倍数。续行只要不小于它、且本身是 4 的倍数
        # 就合规 —— 「层级越深越靠右、每深一级 +4」由此成立（用户口径 2026-11-26）。
        floor = -(-base_column // 4) * 4
        for row, token_start, _stepped, _flat in candidates:
            if row > first_row and not source.text[source.starts[row]:token_start].strip():
                record(row, floor)
                # 基准列本身也记下来：check() 还要接受「基准列 + 4k」这一族写法。
                if bases is not None:
                    bases[row] = base_column

    for row in clash:
        found.pop(row, None)
    return found


def check(source):
    """逐行核对续行的前导列。

    合规判据（2026-11-26，用户口径「一级一个列位、二级比一级靠后一个缩进」）：

        actual ≥ 基准列 且 (actual − 基准列) % 4 == 0      —— 与基准列齐平再逐级 +4
        或 actual ≥ 网格下限 且 actual % 4 == 0            —— 落在四空格网格上

    两族写法在库里都真实存在且都自洽（ethernet 用后者 36/40/44，camera_2d 用前者 22/26）。
    取「或」既放过它们，也仍然挡住「缩到等号左边」和「胡乱缩进」。
    """
    opening_breaks = []
    grouped = {}
    bases = {}
    columns = targets(source, opening_breaks, grouped, bases)
    for opening, operand in opening_breaks:
        yield Finding(opening - 1, operand, "普通表达式的分组左括号后不可直接换行，应在续行逻辑运算符前断行。")
    for row, floor in sorted(columns.items()):
        line = source.code_lines[row]
        if not line.strip():
            continue
        actual = len(line) - len(line.lstrip(" "))
        base = bases.get(row)
        if base is not None and actual >= base and (actual - base) % 4 == 0:
            continue
        if actual % 4 == 0 and actual >= floor:
            continue
        target = base if base is not None else floor
        yield source.line(
            row,
            f"续行应从第 {target + 1} 列起、按四空格逐级缩进（或落在基准列之后的"
            f"四空格网格上），实际为第 {actual + 1} 列。",
            status="warning", level="serious")


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
