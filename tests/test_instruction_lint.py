"""Regression tests for Toolkit 02's tools/instruction_lint.py.

Run from the repository root: python -m unittest discover -s tests
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "02-reliable-ai-workspace-toolkit" / "tools" / "instruction_lint.py"
AGENTS_TEMPLATE = ROOT / "04-ai-assisted-systems-engineering-handbook" / "templates" / "AGENTS_MD_TEMPLATE.md"

SENTINEL = "SENTINELa1s2d3f4g5h6j7k8l9z0x1"


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(TOOL), *args], capture_output=True, text=True, encoding="utf-8")


class InstructionLintTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def write(self, rel: str, text: str) -> Path:
        path = self.dir / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def test_any_character_in_a_path_is_reported(self) -> None:
        """The output is UTF-8 wherever it goes, so a character outside the console's code page cannot stop it."""
        self.write("a" + chr(0x2462) + "/AGENTS.md", "# Agents\n\nUse the tool.\n")
        result = run(str(self.dir))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("a" + chr(0x2462) + "/AGENTS.md", result.stdout)
        self.assertNotIn("Traceback", result.stderr)

    def test_valid_workspace_passes_strict(self) -> None:
        self.write("docs/setup.md", "# Setup\n")
        self.write("AGENTS.md", "# Agents\n\nSetup steps are in [setup](docs/setup.md).\n")
        self.write("CLAUDE.md", "@AGENTS.md\n")
        result = run(str(self.dir), "--strict", "--require")
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_broken_link_fails(self) -> None:
        self.write("AGENTS.md", "# Agents\n\nSee [missing](docs/missing.md).\n")
        result = run(str(self.dir))
        self.assertEqual(result.returncode, 1)
        self.assertIn("broken-link", result.stdout)

    def test_no_files_passes_unless_required(self) -> None:
        self.assertEqual(run(str(self.dir)).returncode, 0)
        result = run(str(self.dir), "--require")
        self.assertEqual(result.returncode, 1)
        self.assertIn("--require", result.stdout)
        result = json.loads(run(str(self.dir), "--require", "--json").stdout)
        self.assertFalse(result["ok"])
        self.assertTrue(result["required_missing"])

    def test_secret_is_never_printed_by_any_finding(self) -> None:
        self.write(
            "AGENTS.md",
            "# Agents\n\n"
            f"See [config](token={SENTINEL}) for setup.\n"
            f"Run `config/token={SENTINEL}.md` first.\n"
            f"Import @token={SENTINEL}.md here.\n",
        )
        for args in ((), ("--json",), ("--strict",)):
            with self.subTest(args=args):
                result = run(str(self.dir), *args)
                self.assertEqual(result.returncode, 1)
                self.assertIn("secret", result.stdout)
                self.assertNotIn(SENTINEL, result.stdout + result.stderr)

    def test_missing_target_error_does_not_print_secret(self) -> None:
        result = run(str(self.dir / f"token={SENTINEL}"))
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(SENTINEL, result.stdout + result.stderr)

    def test_secret_in_folder_name_or_argument_is_never_printed(self) -> None:
        folder = self.dir / f"token={SENTINEL}"
        (folder / "docs").mkdir(parents=True)
        (folder / "docs" / "setup.md").write_text("# Setup\n", encoding="utf-8")
        (folder / "AGENTS.md").write_text("# Agents\n\nSee [setup](docs/setup.md).\n", encoding="utf-8")
        for args in ((str(folder),), (str(folder), "--json"), (str(folder / "AGENTS.md"), "--json")):
            with self.subTest(args=args):
                result = run(*args)
                self.assertEqual(result.returncode, 0, result.stdout)
                self.assertNotIn(SENTINEL, result.stdout + result.stderr)
        for args in ((f"--max-lines=token={SENTINEL}",), ("--max-lines", SENTINEL), ("--token", SENTINEL),
                     (f"--token={SENTINEL}",), ("--json", "--token", SENTINEL), (SENTINEL,)):
            with self.subTest(args=args):
                result = run(str(folder), *args)
                self.assertEqual(result.returncode, 2)
                self.assertNotIn(SENTINEL, result.stdout + result.stderr)
                self.assertIn("error:", result.stderr)
        # argparse quotes and escapes values in its messages; none of that may show the value.
        for value in (f"a\\{SENTINEL}", f"a\t{SENTINEL}", f"a'\"{SENTINEL}", f"a\x01{SENTINEL}", f"-{SENTINEL}"):
            for args in (("--max-lines", value), (f"--max-lines={value}",), ("--json", "--max-lines", value)):
                with self.subTest(args=args):
                    result = run(str(folder), *args)
                    self.assertEqual(result.returncode, 2)
                    self.assertNotIn(SENTINEL, result.stdout + result.stderr)
                    if not value.startswith("-") or "=" in args[-1]:
                        self.assertIn("--max-lines", result.stderr.splitlines()[-1])
        result = run(str(self.dir / f"missing_{SENTINEL}"))
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(SENTINEL, result.stdout + result.stderr)
        self.assertIn("does not exist", result.stderr)

    def test_shipped_agents_template_passes_strict(self) -> None:
        result = run(str(AGENTS_TEMPLATE), "--strict")
        self.assertEqual(result.returncode, 0, result.stdout)


if __name__ == "__main__":
    unittest.main()
