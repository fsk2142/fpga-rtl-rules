"""Regression tests for the FPGA module scaffold command."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills/fpga-module-scaffold/scripts/scaffold_module.py"
)


class ScaffoldTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="fpga-scaffold-")
        self.addCleanup(self.temp.cleanup)
        self.subsystem = Path(self.temp.name)
        self.readme = self.subsystem / "README.md"
        self.original_readme = b"\xef\xbb\xbf# Subsystem\r\n\r\nKeep this text.\r\n"
        self.readme.write_bytes(self.original_readme)

    def scaffold(self, name, *options):
        return subprocess.run(
            [
                sys.executable, str(SCRIPT), "--subsystem", str(self.subsystem),
                "--name", name, "--clock", "i_clk=8", *options,
            ],
            capture_output=True,
            encoding="utf-8",
        )

    def test_standard_layout_and_document_boundaries(self):
        result = self.scaffold("unit_demo")
        self.assertEqual(result.returncode, 0, result.stderr)
        module = self.subsystem / "unit_demo"
        expected = {
            ".fpga-workbench.json",
            "rtl/unit_demo.sv",
            "spec/spec.md",
            "spec/lint.md",
            "spec/debug.md",
            "synth/unit_demo.xdc",
            "synth/run_synth.tcl",
            "synth/synth.md",
            "verif/tb_unit_demo.sv",
            "verif/tb_unit_demo_cov.sv",
            "verif/unit_demo_tb_common.svh",
            "verif/run.do",
            "verif/run_all.ps1",
            "verif/verif.md",
        }
        self.assertEqual(
            {p.relative_to(module).as_posix() for p in module.rglob("*") if p.is_file()},
            expected,
        )
        metadata = json.loads((module / ".fpga-workbench.json").read_text(encoding="utf-8"))
        self.assertEqual(metadata, {"kind": "module", "spec": "spec/spec.md"})
        for bench in ("tb_unit_demo.sv", "tb_unit_demo_cov.sv"):
            self.assertIn('`include "unit_demo_tb_common.svh"',
                          (module / "verif" / bench).read_text(encoding="utf-8"))
        spec = (module / metadata["spec"]).read_text(encoding="utf-8")
        self.assertIn("R65", spec)
        self.assertIn("DATA_W", spec)
        lint = (module / "spec/lint.md").read_text(encoding="utf-8")
        self.assertIn("## 2. 仿真与功能覆盖", lint)
        self.assertIn("## 3. 综合", lint)
        for doc in ("spec/lint.md", "synth/synth.md", "verif/verif.md"):
            self.assertIn("未运行", (module / doc).read_text(encoding="utf-8"))

    def test_multi_clock_scaffold_and_repeat_preserve_edits(self):
        result = self.scaffold("unit_dual", "--clock", "i_aux_clk=12.5", "--part", "xc7a100tfgg484-2")
        self.assertEqual(result.returncode, 0, result.stderr)
        module = self.subsystem / "unit_dual"
        constraints = (module / "synth/unit_dual.xdc").read_text(encoding="utf-8")
        self.assertIn("create_clock -name i_clk -period 8", constraints)
        self.assertIn("create_clock -name i_aux_clk -period 12.5", constraints)
        self.assertNotIn("set_clock_groups", constraints)
        self.assertTrue((module / "synth/report_cdc.tcl").is_file())
        spec = module / "spec/spec.md"
        spec.write_bytes(b"User's specification.\n")
        readme = self.readme.read_bytes()
        self.assertTrue(readme.startswith(self.original_readme))
        self.assertIn(b"(unit_dual/spec/spec.md)\r\n", readme)
        self.assertNotEqual(self.scaffold("unit_dual").returncode, 0)
        self.assertEqual(readme, self.readme.read_bytes())
        self.assertEqual(b"User's specification.\n", spec.read_bytes())
        self.assertEqual(self.scaffold("unit_next").returncode, 0)
        updated = self.readme.read_bytes()
        self.assertEqual(updated.count(b"(unit_dual/spec/spec.md)"), 1)
        self.assertEqual(updated.count(b"(unit_next/spec/spec.md)"), 1)

    def test_invalid_inputs_leave_the_subsystem_untouched(self):
        for name, options in (
            ("../escape", ()),
            ("con", ()),
            ("test_bad_clock", ("--clock", "i_clk=12")),
            ("test_bad_clock", ("--clock", "i_other=NaN")),
            ("test_bad_clock", ("--clock", "i_rst_n=8")),
            ("test_bad_part", ("--part", "[invalid]")),
        ):
            with self.subTest(name=name, options=options):
                self.assertNotEqual(self.scaffold(name, *options).returncode, 0)
                self.assertEqual(list(self.subsystem.iterdir()), [self.readme])
                self.assertEqual(self.readme.read_bytes(), self.original_readme)


if __name__ == "__main__":
    unittest.main()
