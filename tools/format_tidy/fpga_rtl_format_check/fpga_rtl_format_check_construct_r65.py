# -*- coding: utf-8 -*-
"""检查参数守卫的条件生成归属、同名定义和所属模块登记；不改动 RTL。"""

import hashlib
import json
from pathlib import Path
import re

import fpga_rtl_format_common as common
from fpga_rtl_format_common import Finding, Source, run
from fpga_rtl_format_common.layout import read_list

RULE_ID = "R65"
TITLE = "elaboration 守卫的写法与登记"
CATEGORY = "construct"
COVERAGE = "partial"

GUARD = re.compile(r"^[ \t]*(?P<name>\w+(?:_needs_|_supports_only_)\w+)"
                   r"[ \t]+(?P<inst>u_\w+)[ \t]*\([ \t]*\)[ \t]*;", re.M)
MODULE = re.compile(r"(?<![\w$])module\s+(?:(?:automatic|static)\s+)?(\\\S+|[\w$]+)")
BASE = str(Path(__file__).resolve().parents[2])


def base_dir(root=None):
    return Path(root or BASE or common.PROJECT_ROOT).resolve()


def module_dirs(root):
    """复用公共清单校验，不把无效条目静默当作空库。"""
    return [folder.parent for folder in common.module_roots(root)]


def definition_paths(modules, dependency_paths):
    files = set(dependency_paths)
    for module in modules:
        files.update(p for p in (module / "rtl").rglob("*")
                     if p.is_file() and p.suffix.lower() in common.EXTENSIONS)
    return sorted(files)


def registration_paths(root, modules):
    if not modules:
        return []
    manifest = root / "format_tidy/design_modules.json"
    configured = json.loads(manifest.read_text(encoding="utf-8-sig")).get("guard_documents", {})
    if not isinstance(configured, dict):
        raise ValueError("guard_documents 必须按清单模块路径组织")
    files = set()
    for name, paths in configured.items():
        module = root / name
        if Path(name).anchor or module not in modules or not isinstance(paths, list):
            raise ValueError(f"guard_documents 的 {name!r} 必须是已登记模块下的 Markdown 路径列表")
        for value in paths:
            if not isinstance(value, str):
                raise ValueError(f"guard_documents 的 {name!r} 包含非字符串路径")
            relative = Path(value)
            path = module / relative
            if (relative.anchor or relative.suffix.lower() != ".md"
                    or not path.resolve().is_relative_to(module.resolve())):
                raise ValueError(f"guard_documents 的 {value!r} 必须指向 {name!r} 内的 Markdown 文件")
            files.add(path)
    for module in modules:
        files.update((module / "spec").glob("*.md"))
        coverage = module / "verif/coverage.md"
        if coverage.is_file():
            files.add(coverage)
    return sorted(files)


def cache_signature(root=None, dependency_paths=()):
    """守卫定义、登记和清单变化也必须使缓存失效。"""
    try:
        root = base_dir(root)
        modules = module_dirs(root)
        paths = {root / "format_tidy/design_modules.json", *definition_paths(modules, dependency_paths)}
        records = []
        try:
            paths.update(registration_paths(root, modules))
        except (OSError, ValueError, TypeError) as error:
            records.append(("guard_documents", str(error)))
        for path in sorted(paths):
            try:
                records.append((str(path), hashlib.sha256(path.read_bytes()).hexdigest()))
            except OSError as error:
                records.append((str(path), str(error)))
        return [[str(module) for module in modules], records]
    except (OSError, ValueError, TypeError, KeyError) as error:
        return ["unresolved", str(error)]


def statement_end(text, start, limit):
    """已屏蔽源码中的简单语句边界；不能配对时返回 None。"""
    start += len(text[start:limit]) - len(text[start:limit].lstrip())
    first = re.match(r"[A-Za-z_]\w*", text[start:limit])
    keyword = first[0] if first else ""
    if keyword in {"begin", "case", "casez", "casex"}:
        opening = "begin" if keyword == "begin" else "case"
        closing = "end" if opening == "begin" else "endcase"
        pattern = r"\b(?:begin|end)\b" if opening == "begin" else r"\b(?:case|casez|casex|endcase)\b"
        depth = 0
        for token in re.finditer(pattern, text[start:limit]):
            depth += -1 if token[0] == closing else 1
            if depth == 0:
                end = start + token.end()
                label = re.match(r"\s*:\s*[A-Za-z_]\w*", text[end:limit])
                return end + label.end() if label else end
        return None
    if keyword in {"if", "for"}:
        bracket = re.match(r"\s*\(", text[start + len(keyword):limit])
        if not bracket:
            return None
        pos = start + len(keyword) + bracket.end() - 1
        close, _ = read_list(text[:limit], pos, allow_semicolon=keyword == "for")
        end = statement_end(text, close + 1, limit) if close is not None else None
        if keyword == "if" and end is not None:
            tail = re.match(r"\s*else\b", text[end:limit])
            if tail:
                return statement_end(text, end + tail.end(), limit)
        return end
    # 普通声明/实例/赋值只在配对括号外以分号结束。
    stack = []
    pairs = {"(": ")", "[": "]", "{": "}"}
    for pos in range(start, limit):
        char = text[pos]
        if char in pairs:
            stack.append(pairs[char])
        elif char in ")]}":
            if not stack or stack.pop() != char:
                return None
        elif char == ";" and not stack:
            return pos + 1
    return None


def guard_scope(text, pos):
    """返回 (True/False/None, 条件范围)，支持显式和隐式条件生成。"""
    units = list(MODULE.finditer(text, 0, pos))
    if not units:
        return None, None
    unit = units[-1]
    stop = re.search(r"\bendmodule\b", text[unit.end():])
    if not stop:
        return None, None
    limit = unit.end() + stop.start()
    if pos >= limit:
        return None, None
    header = statement_end(text, unit.end(), limit)
    if header is None or pos < header:
        return None, None
    generated = 0
    for token in re.finditer(r"\b(?:generate|endgenerate)\b", text[header:limit]):
        generated += 1 if token[0] == "generate" else -1
        if generated < 0:
            return None, None
    if generated:
        return None, None
    # 模块级条件生成不能由过程内的 if 冒充。
    for proc in re.finditer(r"\b(always(?:_ff|_comb|_latch)?|initial|final|function|task)\b", text[header:pos]):
        start = header + proc.start()
        body = header + proc.end()
        if proc[1] in {"function", "task"}:
            tail = re.search(r"\bend" + proc[1] + r"\b", text[body:limit])
            end = body + tail.end() if tail else None
        else:
            event = re.match(r"\s*@\s*(\(|\*)", text[body:limit])
            if event:
                opening = body + event.end() - 1
                close = read_list(text[:limit], opening)[0] if event[1] == "(" else opening
                body = close + 1 if close is not None else limit
            end = statement_end(text, body, limit)
        if end is None or start <= pos < end:
            return None, None
    uncertain = False
    for branch in re.finditer(r"\bif\s*\(", text[header:pos]):
        start = header + branch.start()
        close = read_list(text[:limit], header + branch.end() - 1)[0]
        end = statement_end(text, start, limit) if close is not None else None
        if end is None:
            uncertain = True
        elif close < pos < end:
            return (None, None) if uncertain else (True, (start, end))
    return (None if uncertain else False), None


def guarded_by_generate(text, pos):
    return guard_scope(text, pos)[0]


def conditional_at(source, pos):
    depth = 0
    for region in source.regions:
        if region.start() >= pos:
            break
        if region.lastgroup == "directive":
            name = re.match(r"\s*`(\w+)", region[0])[1]
            depth += 1 if name in {"ifdef", "ifndef"} else -1 if name == "endif" else 0
    return depth != 0


def check(source):
    guards = list(GUARD.finditer(source.code))
    if not guards:
        return
    root = base_dir(source.project_root)
    try:
        modules = module_dirs(root)
        files = definition_paths(modules, source.dependency_paths)
    except (OSError, ValueError, TypeError, KeyError) as error:
        yield source.uncertain(f"R65 工程上下文无法读取：{error}", guards[0].start())
        return

    sources = [source]
    errors = []
    for path in files:
        if path == source.path:
            continue
        try:
            item = Source(path.read_bytes(), path.suffix, path.name)
            if item.encoding_error is not None:
                raise ValueError("RTL 不能按 UTF-8 解码")
            sources.append(item)
        except (OSError, ValueError) as error:
            errors.append(f"{path}: {error}")

    owners = [module for module in modules if source.path is not None
              and source.path.is_relative_to(module / "rtl")]
    documents = []
    if len(owners) == 1:
        try:
            for path in registration_paths(root, modules):
                if path.is_relative_to(owners[0]):
                    documents.append(path.read_text(encoding="utf-8-sig"))
        except (OSError, ValueError, TypeError) as error:
            errors.append(str(error))

    for guard in guards:
        name = guard["name"]
        scope, span = guard_scope(source.code, guard.start())
        conditional = conditional_at(source, guard.start()) or (span and any(
            span[0] < region.start() < span[1] and region.lastgroup == "directive"
            and re.match(r"\s*`(?:ifdef|ifndef|elsif|else|endif|include)\b", region[0]) for region in source.regions))
        included = any(region.start() < guard.start() and region.lastgroup == "directive"
                       and re.match(r"\s*`include\b", region[0]) for region in source.regions)
        if scope is None or conditional or included:
            yield Finding(*guard.span("name"), f"{name} 的生成分支受预处理或未解析结构影响，归属未确认。", "unresolved", None)
            continue
        if not scope:
            yield Finding(*guard.span("name"), f"{name} 不在 generate 的 if 分支里；守卫未受条件生成保护。")
            continue
        definitions = []
        for item in sources:
            code = list(item.code)
            escaped = [region for region in item.regions if region.lastgroup == "escaped"]
            for region in escaped:
                code[region.start():region.end()] = item.text[region.start():region.end()]
            for match in MODULE.finditer("".join(code)):
                if match[1].lstrip("\\") == name and not any(
                        region.start() <= match.start() < region.end() for region in escaped):
                    definitions.append((item, match))
        if definitions:
            certain = any(not conditional_at(item, match.start()) for item, match in definitions)
            yield Finding(*guard.span("name"), f"{name} 已存在同名模块定义，不能保持故意无定义的参数守卫。",
                          "warning" if certain else "review", "serious" if certain else None)
            continue
        if errors:
            yield Finding(*guard.span("name"), f"{name} 的定义/登记范围读取未完成：{errors[0]}", "unresolved", None)
            continue
        if len(owners) != 1:
            yield Finding(*guard.span("name"), f"{name} 缺少有效清单或所属模块不唯一。", "unresolved", None)
            continue
        identifier = re.compile(r"(?<![\w$])" + re.escape(name) + r"(?![\w$])")
        registered = any(identifier.search(text) for text in documents)
        if not registered:
            yield Finding(*guard.span("name"), f"{name} 没有在 spec/*.md、verif/coverage.md 或 guard_documents "
                          "指定的所属模块文档里确认登记。", "review", None)


if __name__ == "__main__":
    raise SystemExit(run(single=RULE_ID))
