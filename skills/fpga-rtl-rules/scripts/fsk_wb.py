"""Stable command-line entry for FSK Workbench and its standalone RTL skill."""

import argparse
from pathlib import Path
import subprocess
import sys


SKILL = Path(__file__).resolve().parents[1]
TIDY = SKILL / "tools/format_tidy"
CHECK_DIR = TIDY / "fpga_rtl_format_check"
CHECK = CHECK_DIR / "fpga_rtl_format_check_all.py"
CLEANUP = TIDY / "fpga_rtl_format_cleanup/fpga_rtl_format_cleanup.py"


def python_command(script, args):
    return [sys.executable, "-X", "utf8", "-B", str(script), *map(str, args)]


def main(argv=None):
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    args = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(description="FSK FPGA Workbench", allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", add_help=False, help="检查 RTL，支持 core 和 full")
    commands.add_parser("tidy", add_help=False, help="预演或应用支持的格式整理")
    commands.add_parser("new", add_help=False, help="从模板创建 FPGA 模块")
    status = commands.add_parser("status", help="只读扫描模块及已有证据")
    status.add_argument("root", type=Path, nargs="?", default=Path.cwd(), help="模块或子系统根目录")
    status.add_argument("--json", action="store_true", help="输出 UTF-8 JSON")
    core = status.add_mutually_exclusive_group()
    core.add_argument("--core-report", type=Path, help="与该工程根对应的 core JSON 报告")
    core.add_argument("--check", action="store_true", help="即时运行一次只读 core 检查")

    if args and args[0] in {"check", "tidy", "new"}:
        command, *tail = args
        scripts = {"check": CHECK, "tidy": CLEANUP,
                   "new": SKILL.parent / "fpga-module-scaffold/scripts/scaffold_module.py"}
        script = scripts[command]
        if command == "new" and not script.is_file():
            parser.error("new 需要安装同级 fpga-module-scaffold，或直接运行该 Skill 的 scaffold_module.py。")
        return subprocess.run(python_command(script, tail), check=False).returncode

    options = parser.parse_args(args)
    sys.dont_write_bytecode = True
    from workbench_status import collect, render

    try:
        report = collect(options.root, options.core_report, options.check)
        render(report, options.json)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
