"""Regression tests for scripts/build_release.py's ZIPs.

Run from the repository root: python -m unittest discover -s tests
"""
from __future__ import annotations

import importlib.util
import shlex
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "build_release.py"


def load_script():
    spec = importlib.util.spec_from_file_location("build_release", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify(folder: Path) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "verify", str(folder)], capture_output=True, text=True, encoding="utf-8"
    )


class CommandLineTests(unittest.TestCase):
    def test_any_character_in_a_path_is_reported(self) -> None:
        """The output is UTF-8 wherever it goes, so a character outside the console's code page cannot stop it."""
        with tempfile.TemporaryDirectory() as tmp:
            result = verify(Path(tmp) / ("a" + chr(0x2462)))
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("a" + chr(0x2462), result.stdout + result.stderr)
        self.assertNotIn("Traceback", result.stderr)


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.script = load_script()
        cls.tmp = tempfile.TemporaryDirectory()
        cls.release = cls.script.build_zips("HEAD", Path(cls.tmp.name) / "release", quiet=True)
        cls.folders = [toolkit["folder"] for toolkit in cls.script.TOOLKITS]

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def archives(self) -> list[Path]:
        return sorted(self.release.glob("*.zip"))

    def test_entries_do_not_depend_on_the_build_machine(self) -> None:
        """Stored, not compressed, with fixed attributes: zlib, Python, and the OS cannot change the bytes."""
        self.assertEqual(len(self.archives()), 4)
        for archive in self.archives():
            with zipfile.ZipFile(archive) as opened:
                infos = opened.infolist()
                self.assertTrue(infos)
                times = {info.date_time for info in infos}
                self.assertEqual(len(times), 1, archive.name)
                for info in infos:
                    self.assertEqual(info.compress_type, zipfile.ZIP_STORED, info.filename)
                    self.assertEqual(info.create_system, 3, info.filename)
                    self.assertEqual(info.external_attr, 0o100644 << 16, info.filename)

    def test_verify_passes_on_a_rebuild_and_fails_on_a_changed_byte(self) -> None:
        result = verify(self.release)
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual(result.stdout.count("MATCH"), 6, result.stdout)
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp)
            for path in self.release.iterdir():
                data = path.read_bytes()
                if path.name == self.archives()[0].name:
                    data = data[:-1] + bytes([data[-1] ^ 1])
                (copy / path.name).write_bytes(data)
            result = verify(copy)
        self.assertEqual(result.returncode, 1, result.stdout)
        self.assertIn(f"DIFFERS  {self.archives()[0].name}", result.stdout)

    def test_unzipped_side_by_side_matches_a_clone(self) -> None:
        tracked = set(
            subprocess.run(
                ["git", "-C", str(ROOT), "ls-tree", "-r", "--name-only", "HEAD", "--", *self.folders],
                capture_output=True, text=True, check=True,
            ).stdout.splitlines()
        )
        with tempfile.TemporaryDirectory() as tmp:
            for archive in self.archives():
                with zipfile.ZipFile(archive) as opened:
                    opened.extractall(tmp)
            unpacked = {p.relative_to(tmp).as_posix() for p in Path(tmp).rglob("*") if p.is_file()}
            self.assertEqual(unpacked, tracked)
            # The command Toolkit 03's orchestration guide prints for checking a task order,
            # run as printed on a filled order, from the unzipped 03 folder.
            toolkit = Path(tmp) / "03-autonomous-agent-specification-evaluation-toolkit"
            guide = (toolkit / "ORCHESTRATION_GUIDE.md").read_text(encoding="utf-8")
            command = next(line for line in guide.splitlines()
                           if line.startswith("python ../04-") and "template_check.py my_order.md" in line)
            spec = importlib.util.spec_from_file_location(
                "unzipped_template_check", Path(tmp) / "04-ai-assisted-systems-engineering-handbook/tools/template_check.py")
            tool = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(tool)
            template = tool.parse_template(toolkit / "templates" / "TASK_ORDER_TEMPLATE.md")
            order = f"# {template['title']}\n\n" + "".join(
                f"## {display}\nWritten for this order.\n\n" for display, _ in template["fields"])
            (toolkit / "my_order.md").write_text(order, encoding="utf-8")
            result = subprocess.run(
                [sys.executable, *shlex.split(command)[1:]], cwd=toolkit, capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn(f"Sections: {len(template['fields'])} of {len(template['fields'])} present", result.stdout)
        self.assertIn("Result: PASS", result.stdout)


if __name__ == "__main__":
    unittest.main()
