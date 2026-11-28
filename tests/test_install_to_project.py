"""Exercise the Workbench installer using isolated projects and source trees."""

import os
from pathlib import Path
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/install_to_project.py"
SKILLS = {
    "fpga-handoff-release", "fpga-module-scaffold", "fpga-rtl-rules",
    "fpga-synth-audit", "fpga-verif-flow",
}


class ProjectInstallTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="fpga-install-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name).resolve()
        self.source = self.root / "workbench checkout"
        self.project = self.root / "target project"
        self.project.mkdir()
        self.shared = self.project / ".agents/skills"
        self.deepseek = self.project / ".dsh/skills"
        self.agents = self.project / "AGENTS.md"
        self.script = self.source / "scripts" / SCRIPT.name
        self.script.parent.mkdir(parents=True)
        shutil.copyfile(SCRIPT, self.script)
        for name in (*SKILLS, "other-skill"):
            skill = self.source / "skills" / name
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_bytes(f"# {name}\n".encode())
        self.rtl = self.source / "skills/fpga-rtl-rules"
        (self.rtl / "scripts").mkdir()
        (self.rtl / "scripts/fsk_wb.py").write_bytes(b"print('Workbench CLI')\n")

    def install(self, host="all", *options, target=None):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(self.script), "--target", str(target or self.project),
             "--host", host, *options],
            capture_output=True, encoding="utf-8",
        )

    def assert_installed(self, result):
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_copy_installs_only_bundled_skills_and_is_idempotent(self):
        original_agents = (
            b"\xef\xbb\xbf# Local rules\r\n\r\n"
            b"<!-- Notes about FSK-FPGA-WORKBENCH -->\r\nExisting instructions."
        )
        self.agents.write_bytes(original_agents)
        edited_at = self.agents.stat().st_mtime_ns
        unrelated = self.shared / "my-skill"
        unrelated.mkdir(parents=True)
        (unrelated / "SKILL.md").write_bytes(b"Local skill.\n")

        self.assert_installed(self.install())
        self.assertEqual({path.name for path in self.shared.iterdir()}, SKILLS | {"my-skill"})
        self.assertFalse(self.deepseek.exists())
        self.assertEqual((unrelated / "SKILL.md").read_bytes(), b"Local skill.\n")
        cli = self.shared / "fpga-rtl-rules/scripts/fsk_wb.py"
        self.assertEqual(cli.read_bytes(), b"print('Workbench CLI')\n")
        self.assertFalse(cli.parent.parent.is_symlink())
        self.assertEqual(self.agents.read_bytes(), original_agents)
        self.assert_installed(self.install())
        self.assertEqual(self.agents.read_bytes(), original_agents)
        self.assertEqual(self.agents.stat().st_mtime_ns, edited_at)

    def test_managed_upgrade_removes_only_unchanged_old_contents(self):
        obsolete = self.rtl / "scripts/obsolete.py"
        obsolete.write_bytes(b"old\n")
        self.assert_installed(self.install("codex"))
        self.assertFalse(self.agents.exists())
        original_agents = (
            b"\xef\xbb\xbf# Before\r\n\r\n"
            b"<!-- BEGIN FSK-FPGA-WORKBENCH -->\r\nold block\r\n"
            b"<!-- END FSK-FPGA-WORKBENCH -->\r\n\r\nNotes after.\nLast line."
        )
        self.agents.write_bytes(original_agents)
        obsolete.unlink()
        (self.rtl / "scripts/fsk_wb.py").write_bytes(b"print('Updated CLI')\n")

        self.assert_installed(self.install("codex"))
        installed_scripts = self.shared / "fpga-rtl-rules/scripts"
        self.assertFalse((installed_scripts / "obsolete.py").exists())
        self.assertEqual((installed_scripts / "fsk_wb.py").read_bytes(), b"print('Updated CLI')\n")
        self.assertEqual(self.agents.read_bytes(), original_agents)

    def test_foreign_skill_is_not_overwritten(self):
        foreign = self.shared / "fpga-verif-flow/SKILL.md"
        foreign.parent.mkdir(parents=True)
        foreign.write_bytes(b"Local version.\n")
        result = self.install()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("fpga-verif-flow", result.stderr)
        self.assertEqual(foreign.read_bytes(), b"Local version.\n")
        self.assertEqual(list(self.shared.iterdir()), [foreign.parent])
        self.assertFalse(self.agents.exists())

    def test_local_changes_to_managed_skill_block_upgrade(self):
        self.assert_installed(self.install())
        installed = self.shared / "fpga-verif-flow"
        original = (installed / "SKILL.md").read_bytes()
        for path in (installed / "SKILL.md", installed / "local-notes.md"):
            with self.subTest(local_file=path.name):
                path.write_bytes(b"Local content.\n")
                result = self.install()
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("fpga-verif-flow", result.stderr)
                self.assertEqual(path.read_bytes(), b"Local content.\n")
                self.assertFalse(self.agents.exists())
                path.unlink()
                (installed / "SKILL.md").write_bytes(original)

    def test_failed_skill_publish_restores_previous_skills(self):
        self.assert_installed(self.install())
        previous = self.source / "skills/fpga-module-scaffold/SKILL.md"
        installed_scaffold = self.shared / "fpga-module-scaffold"
        installed_rtl = self.shared / "fpga-rtl-rules"
        originals = [path.joinpath("SKILL.md").read_bytes() for path in (installed_scaffold, installed_rtl)]
        previous.write_bytes(b"# Updated scaffold\n")
        (self.rtl / "SKILL.md").write_bytes(b"# Updated RTL rules\n")

        installer = runpy.run_path(str(self.script))
        rename = Path.rename

        def fail_rtl_publish(path, target):
            if target == installed_rtl and path.name == installed_rtl.name:
                raise PermissionError("The staged RTL skill cannot be moved")
            return rename(path, target)

        with patch.object(Path, "rename", fail_rtl_publish):
            with self.assertRaises(PermissionError):
                installer["install"](self.project, "all", "copy")
        self.assertFalse(self.agents.exists())
        self.assertEqual([path.joinpath("SKILL.md").read_bytes() for path in (installed_scaffold, installed_rtl)],
                         originals)
        self.assertEqual(list(self.project.glob(".fpga-workbench-install*")), [])
        self.assert_installed(self.install())

    def test_all_rejects_stale_deepseek_shadow_before_installing(self):
        self.assert_installed(self.install("deepseek"))
        self.assertFalse(self.shared.exists())
        shadow_file = self.deepseek / "fpga-rtl-rules/SKILL.md"
        old_skill = shadow_file.read_bytes()
        (self.rtl / "SKILL.md").write_bytes(b"# Updated RTL rules\n")

        result = self.install()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(".dsh", result.stderr)
        self.assertIn("fpga-rtl-rules", result.stderr)
        self.assertFalse(self.shared.exists())
        self.assertFalse(self.agents.exists())
        self.assertEqual(shadow_file.read_bytes(), old_skill)
        self.assert_installed(self.install("deepseek"))
        self.assert_installed(self.install())
        self.assertEqual(shadow_file.read_bytes(), b"# Updated RTL rules\n")
        self.assertEqual((self.shared / "fpga-rtl-rules/SKILL.md").read_bytes(), shadow_file.read_bytes())

    def test_missing_target_is_not_created(self):
        target = self.root / "missing project"
        self.assertNotEqual(self.install(target=target).returncode, 0)
        self.assertFalse(target.exists())

    def test_symlink_mode_is_explicit_and_reusable_when_supported(self):
        result = self.install("all", "--mode", "symlink")
        if result.returncode:
            self.assertIn("symlink", result.stderr.lower())
            self.assertIn("--mode copy", result.stderr)
            self.assertFalse(self.agents.exists())
            self.assertFalse(self.shared.exists())
            return
        installed = self.shared / "fpga-rtl-rules"
        self.assertTrue(installed.is_symlink())
        self.assertEqual(installed.resolve(), self.rtl.resolve())
        self.assert_installed(self.install("all", "--mode", "symlink"))
        self.assert_installed(self.install())
        self.assertFalse(installed.is_symlink())
        self.assertEqual((installed / "SKILL.md").read_bytes(), (self.rtl / "SKILL.md").read_bytes())

    def test_linked_destination_parent_is_rejected_when_supported(self):
        external = self.root / "external"
        external.mkdir()
        if os.name == "nt":
            junction = subprocess.run(
                ["cmd", "/d", "/c", "mklink", "/j", str(self.shared.parent), str(external)],
                capture_output=True,
            )
            if junction.returncode:
                self.skipTest("Windows directory junctions are unavailable")
        else:
            self.shared.parent.symlink_to(external, target_is_directory=True)

        result = self.install("codex")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn(".agents", result.stderr)
        self.assertEqual(list(external.iterdir()), [])
        self.assertFalse(self.agents.exists())


if __name__ == "__main__":
    unittest.main()
