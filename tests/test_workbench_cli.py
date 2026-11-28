import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


ROOT = Path(__file__).resolve().parents[1]
CLI = ROOT / "scripts/fsk_wb.py"
RTL_SKILL = ROOT / "skills/fpga-rtl-rules"


class WorkbenchCliTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name)
        self.module = self.project / "counter"
        self.rtl = self.module / "rtl/counter.sv"
        self.rtl.parent.mkdir(parents=True)
        template = RTL_SKILL / "assets/templates/rtl_register_template.sv"
        self.rtl.write_bytes(template.read_text(encoding="utf-8").encode("utf-8"))
        (self.module / ".fpga-workbench.json").write_text(
            '{"kind":"module","spec":"spec/spec.md","clocks":{"i_clk":8}}', encoding="utf-8")

    def run_cli(self, *args, script=CLI):
        return subprocess.run(
            [sys.executable, "-B", str(script), *map(str, args)], cwd=self.project,
            text=True, encoding="utf-8", capture_output=True)

    def status(self, *args):
        result = self.run_cli("status", ".", "--json", *args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)["modules"][0]

    def test_status_reads_clocks_and_inventory_without_claiming_verification(self):
        synth = self.module / "synth"
        synth.mkdir()
        (synth / "report_cdc.tcl").touch()
        (synth / "synth.md").write_text("未运行。", encoding="utf-8")
        entry = self.status()
        self.assertEqual(entry["clocking"], "single_clock")
        self.assertTrue(entry["cdc_script"])
        self.assertEqual(entry["rtl_files"], 1)
        self.assertEqual(entry["synthesis"]["status"], "not_run")
        self.assertEqual(entry["verification"]["status"], "no_evidence")
        self.assertEqual(entry["core"]["status"], "not_checked")
        self.assertFalse((self.project / ".format-tidy").exists())

    def test_status_requires_current_and_complete_core_report(self):
        report = self.project / "report.json"
        checked = self.run_cli("check", "--root", ".", "--profile", "core", "--json", self.rtl)
        self.assertEqual(checked.returncode, 0, checked.stderr + checked.stdout)
        report.write_text(checked.stdout, encoding="utf-8")
        self.assertEqual(self.status("--core-report", report)["core"]["status"], "pass")
        self.rtl.write_bytes(self.rtl.read_bytes() + b"// content changed\n")
        self.assertEqual(self.status("--core-report", report)["core"]["status"], "stale")
        data = json.loads(checked.stdout)
        data["files"] = []
        report.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(self.status("--core-report", report)["core"]["status"], "incomplete")
        data["checker_signature"] = "previous-checker"
        report.write_text(json.dumps(data), encoding="utf-8")
        self.assertEqual(self.status("--core-report", report)["core"]["reason"], "checker_changed")

    def test_status_with_check_uses_actual_current_results(self):
        entry = self.status("--check")
        self.assertEqual(entry["core"]["status"], "pass")
        self.assertFalse((self.project / ".format-tidy").exists())

    def test_status_tracks_artifacts_and_possible_staleness(self):
        verif = self.module / "verif"
        verif.mkdir()
        log = verif / "tb_counter.log"
        log.write_text("evidence", encoding="utf-8")
        os.utime(log, (10, 10))
        self.assertEqual(self.status()["verification"]["status"], "possibly_stale")
        log.touch()
        self.assertEqual(self.status()["verification"]["status"], "evidence_present")

    def test_cli_standalone_skill_resolves_its_own_tools(self):
        copied = self.project / ".agents/skills/fpga-rtl-rules"
        shutil.copytree(RTL_SKILL, copied)
        cli = copied / "scripts/fsk_wb.py"
        for command in ("check", "tidy"):
            result = self.run_cli(command, "--help", script=cli)
            self.assertEqual(result.returncode, 0, result.stderr)
        missing = self.run_cli("new", "--help", script=cli)
        self.assertNotEqual(missing.returncode, 0)
        self.assertIn("fpga-module-scaffold", missing.stderr)

    def test_tidy_reports_its_own_options(self):
        result = self.run_cli("tidy", "--help")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--dry-run", result.stdout)


if __name__ == "__main__":
    unittest.main()
