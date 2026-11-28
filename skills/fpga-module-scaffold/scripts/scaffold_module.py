#!/usr/bin/env python3
"""Create an independent FPGA module and register it in the subsystem README."""

import argparse
from contextlib import ExitStack
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import os
from pathlib import Path
import re
from tempfile import TemporaryDirectory


SKILL = Path(__file__).resolve().parents[1]
TEMPLATES = SKILL / "assets/templates"
RTL_TEMPLATE = SKILL.parent / "fpga-rtl-rules/assets/templates/rtl_register_template.sv"
IDENTIFIER = r"[a-z][a-z0-9]*(?:_[a-z0-9]+)*"
WINDOWS_DEVICE = r"con|prn|aux|nul|com[1-9]|lpt[1-9]"
# Lowercase SystemVerilog keywords are reserved for the unescaped module name.
SV_KEYWORDS = frozenset("""
accept_on alias always always_comb always_ff always_latch and assert assign assume automatic
before begin bind bins binsof bit break buf bufif0 bufif1 byte case casex casez cell chandle
checker class clocking cmos config const constraint context continue cover covergroup coverpoint
cross deassign default defparam design disable dist do edge else end endcase endchecker endclass
endclocking endconfig endfunction endgenerate endgroup endinterface endmodule endpackage
endprimitive endprogram endproperty endsequence endspecify endtable endtask enum event eventually
expect export extends extern final first_match for force foreach forever fork forkjoin function
generate genvar global highz0 highz1 if iff ifnone ignore_bins illegal_bins implements implies
import incdir include initial inout input inside instance int integer interconnect intersect
interface join join_any join_none large let liblist library local localparam logic longint
macromodule matches medium modport module nand negedge nettype new nexttime nmos nor
noshowcancelled not notif0 notif1 null or output package packed parameter pmos posedge primitive
priority program property protected pull0 pull1 pulldown pullup pulmos pure rand randc randcase
randsequence rcmos real realtime ref reg reject_on release repeat restrict return rnmos rpmos
rtran rtranif0 rtranif1 s_always s_eventually s_nexttime s_until s_until_with scalared sequence
shortint shortreal showcancelled signed small soft solve specify specparam static string strong
strong0 strong1 struct super supply0 supply1 sync_accept_on sync_reject_on table tagged task
this throughout time timeprecision timeunit tran tranif0 tranif1 tri tri0 tri1 triand trior trireg
type typedef union unique unique0 unsigned until until_with untyped use uwire var vectored
virtual void wait wait_order wand weak weak0 weak1 while wildcard wire with within wor xnor xor
""".split())


@dataclass(frozen=True)
class Domain:
    index: int
    clock: str
    period: str

    @property
    def names(self):
        suffix = "" if self.index == 1 else f"_{self.index}"
        return {
            "i_clk": self.clock,
            "i_rst_n": f"i_rst{suffix}_n",
            "i_en": f"i_en{suffix}",
            "i_data": f"i_data{suffix}",
            "o_data": f"o_data{suffix}",
            "data_d": f"data{suffix}_d",
        }


def parse_domain(index, raw):
    clock, _, period = raw.partition("=")
    if not re.fullmatch("i_" + IDENTIFIER, clock):
        raise ValueError(f"Invalid input clock port in {raw!r}; expected i_name=PERIOD_NS")
    if not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,3})?", period) or Decimal(period) <= 0:
        raise ValueError(f"Invalid period in {raw!r}; expected a positive ns value with at most 3 decimal places")
    return Domain(index, clock, format(Decimal(period).normalize(), "f"))


def expand_domains(template, domains):
    blocks = []
    for domain in domains:
        names = domain.names
        block = re.sub(r"\b(i_clk|i_rst_n|i_en|i_data|o_data|data_d)\b",
                       lambda match: names[match[0]], template)
        if len(domains) > 1:
            block = block.replace("//---- ", f"//---- 第{domain.index}时钟域")
        blocks.append(block)
    return blocks


def render_rtl(name, domains):
    text = RTL_TEMPLATE.read_text(encoding="utf-8")
    current_date = date.today().isoformat()
    fields = {
        "File Name    ": f"{name}.sv",
        "Module Name  ": name,
        "Created Date ": current_date,
        "Updated Date ": current_date,
    }
    for label, value in fields.items():
        text = re.sub(rf"^// {label}:.*$", f"// {label}: {value}".ljust(84) + "//",
                      text, count=1, flags=re.MULTILINE)

    if len(domains) > 1:
        text = text.replace(
            "// 复位清零；使能时在时钟正沿采样输入；未使能时保持输出。",
            "// 各时钟域独立在正沿清零或采样，未使能时保持输出。",
        )

    ports_start = text.index("//---- 时钟与复位 ----")
    ports_end = text.index("\n    );", ports_start)
    ports = ",\n\n".join(expand_domains(text[ports_start:ports_end], domains))
    text = text[:ports_start] + ports + text[ports_end:]
    for title in ("数据寄存", "输出连接", "使能采样"):
        start = text.index(f"//---- {title} ----")
        end = text.index("\n\n//====", start)
        text = text[:start] + "\n\n".join(expand_domains(text[start:end], domains)) + text[end:]
    return text.replace("module rtl_register_template # (", f"module {name} # (", 1)


def bench_domain(domain):
    signals = [f"    bit {domain.clock} = 0;"]
    inputs = tuple(domain.names[key] for key in ("i_rst_n", "i_en", "i_data"))
    for port in inputs:
        width = "[DATA_W-1:0] " if port == domain.names["i_data"] else ""
        signals.append(f"    logic {width}{port} = '0;")
    signals.append(f"    wire [DATA_W-1:0] {domain.names['o_data']};")
    signals.append(f"    always #({domain.period}.0ns / 2.0) {domain.clock} = ~{domain.clock};"
                   if "." not in domain.period else
                   f"    always #({domain.period}ns / 2.0) {domain.clock} = ~{domain.clock};")
    connections = [f"        .{port}({port})" for port in (domain.clock, *inputs, domain.names["o_data"])]
    task = (TEMPLATES / "verif/domain_task.inc").read_text(encoding="utf-8")
    task_values = {key.upper(): value for key, value in domain.names.items()}
    task_values["INDEX"] = str(domain.index)
    return "\n".join(signals), connections, substitute(task, task_values).rstrip()


def substitute(source, values):
    return re.sub(r"@@([A-Z0-9_]+)@@", lambda match: values[match[1]], source)


def render_templates(name, domains, part):
    rendered_domains = [bench_domain(domain) for domain in domains]
    rtl_ports = [
        f"| `{d.clock}` | 输入 | 1 | 第 {d.index} 域正沿时钟 |"
        f"\n| `{d.names['i_rst_n']}` | 输入 | 1 | 同步低有效复位 |"
        f"\n| `{d.names['i_en']}` | 输入 | 1 | 采样使能 |"
        f"\n| `{d.names['i_data']}` | 输入 | `DATA_W` | 待采样数据 |"
        f"\n| `{d.names['o_data']}` | 输出 | `DATA_W` | 寄存器当前值 |"
        for d in domains
    ]
    values = {
        "MODULE": name,
        "PART": part or "",
        "PART_DOC": f"`{part}`" if part else "待指定。执行综合时用 `-tclargs <part>` 提供器件。",
        "DOMAIN_ROWS": "\n".join(
            f"| {d.index} | `{d.clock}` | {d.period} | `{d.names['i_rst_n']}` |"
            for d in domains
        ),
        "PORT_ROWS": "\n".join(rtl_ports),
        "CLOCKS": " ".join(domain.clock for domain in domains),
        "CLOCK_CONSTRAINTS": "\n".join(
            "create_clock -name {clock} -period {period} [get_ports {{{clock}}}]".format(
                clock=d.clock, period=d.period,
            ) for d in domains
        ),
        "TB_SIGNALS": "\n\n".join(signals for signals, _, _ in rendered_domains),
        "TB_CONNECTIONS": ",\n".join(
            connection for _, connections, _ in rendered_domains for connection in connections
        ),
        "TB_TASKS": "\n\n".join(task for _, _, task in rendered_domains),
        "TB_FORK": "\n".join(f"            exercise_domain_{d.index}();" for d in domains),
        "TB_COV_DECLARATIONS": "\n".join(
            f"    domain_coverage cov_{d.index} = new;" for d in domains
        ),
        "TB_COV_CHECKS": "\n".join(
            f"        if (cov_{d.index}.get_inst_coverage() != 100.0)\n"
            f'            $fatal(1, "Domain {d.index} smoke bins incomplete");'
            for d in domains
        ),
        "TB_TIMEOUT": f"{max(Decimal(d.period) for d in domains) * 8:f}ns",
        "CDC_DOC": (
            "\n多时钟 CDC 报告使用本次综合检查点，从模块根目录运行以下命令。\n\n"
            "```powershell\nvivado -mode batch -source synth/report_cdc.tcl\n```\n\n"
            "报告输出为 `synth/cdc.rpt`。核对时钟和覆盖范围，再登记 CDC 结论。\n"
            if len(domains) > 1 else ""
        ),
    }
    files = {Path("rtl") / f"{name}.sv": render_rtl(name, domains)}
    for source in sorted(TEMPLATES.rglob("*.tmpl")):
        if len(domains) == 1 and source.name == "report_cdc.tcl.tmpl":
            continue
        file = source.relative_to(TEMPLATES).as_posix().removesuffix(".tmpl")
        file = Path(substitute(file, values))
        files[file] = substitute(source.read_text(encoding="utf-8"), values)
    return files


def linked(path):
    return path.is_symlink() or getattr(path, "is_junction", lambda: False)()


README_START = "<!-- fpga-workbench:modules -->"
README_END = "<!-- /fpga-workbench:modules -->"


def readme_with_entry(original, name):
    text = original.decode("utf-8-sig")
    newline = "\r\n" if "\r\n" in text else "\n"
    if re.search(
        rf"(?im)(?:\]\((?:\./)?{name}(?:/spec/spec\.md|/)?\)|^\s*\|\s*`{name}`\s*\|)", text
    ):
        return original
    entry = f"- [`{name}`]({name}/spec/spec.md)"
    if README_START not in text and README_END not in text:
        padding = newline if text.endswith(newline) else newline * 2
        text += (padding if text else "# 子系统" + newline * 2)
        text += newline.join(("## 新增标准模块", "", README_START, entry, README_END, ""))
    elif (text.count(README_START) == text.count(README_END) == 1
          and text.index(README_START) < text.index(README_END)):
        text = text.replace(README_END, entry + newline + README_END)
    else:
        raise ValueError("README.md has an invalid FPGA workbench module list")
    encoding = "utf-8-sig" if original.startswith(b"\xef\xbb\xbf") else "utf-8"
    return text.encode(encoding)


def create_module(subsystem, name, files):
    lock = subsystem / ".fpga-workbench-scaffold.lock"
    lock.mkdir()
    try:
        module = subsystem / name
        if module.exists() or linked(module):
            raise FileExistsError(f"Module path already exists: {module}")
        readme = subsystem / "README.md"
        if linked(readme) or (readme.exists() and not readme.is_file()):
            raise ValueError("README.md must be a regular file")
        readme_exists = readme.is_file()
        original = readme.read_bytes() if readme_exists else b""
        updated = readme_with_entry(original, name)
        with TemporaryDirectory(prefix=".fpga-workbench-", dir=subsystem) as temporary:
            staging = Path(temporary)
            payload = staging / "module"
            for file, content in files.items():
                destination = payload / file
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(content.encode("utf-8"))
            proposed_readme = staging / "README.md"
            if updated != original:
                proposed_readme.write_bytes(updated)
            with ExitStack() as rollback:
                module.mkdir()
                rollback.callback(module.rmdir)
                for source in sorted(payload.iterdir()):
                    destination = module / source.name
                    source.rename(destination)
                    rollback.callback(destination.rename, source)
                if updated != original:
                    if (linked(readme) or readme.exists() != readme_exists
                        or (readme_exists and readme.read_bytes() != original)):
                        raise ValueError("README.md changed during generation; retry with the current file")
                    os.replace(proposed_readme, readme)
                rollback.pop_all()
        return module
    finally:
        lock.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subsystem", required=True, type=Path, help="Existing subsystem directory")
    parser.add_argument("--name", required=True, help="New lower_snake_case SystemVerilog module name")
    parser.add_argument("--clock", action="append", required=True, metavar="PORT=PERIOD_NS",
                        help="Input clock and period in ns; repeat for each independent domain")
    parser.add_argument("--part", help="Vivado part string; may also be supplied at synthesis time")
    args = parser.parse_args()
    try:
        if (not re.fullmatch(IDENTIFIER, args.name) or args.name in SV_KEYWORDS
            or re.fullmatch(WINDOWS_DEVICE, args.name) or len(args.name) > 64):
            raise ValueError("Module name must be a lower_snake_case identifier of at most 64 characters")
        if args.part is not None and not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9-]*", args.part):
            raise ValueError("Invalid Vivado part string")
        domains = [parse_domain(index, raw) for index, raw in enumerate(args.clock, 1)]
        all_ports = [port for domain in domains for port in domain.names.values()]
        if len(set(all_ports)) != len(all_ports):
            raise ValueError("Clock port names must be distinct from each other and the generated signal names")
        if not args.subsystem.is_dir() or linked(args.subsystem):
            raise ValueError("--subsystem must be an existing directory")
        subsystem = args.subsystem.resolve()
        if (subsystem / ".fpga-workbench.json").exists():
            raise ValueError("--subsystem must refer to a subsystem, outside any module")
        module = create_module(subsystem, args.name, render_templates(args.name, domains, args.part))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(module)


if __name__ == "__main__":
    main()
