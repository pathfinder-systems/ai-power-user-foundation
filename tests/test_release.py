"""Regression tests for scripts/build_release.py's ZIPs.

Run from the repository root: python -m unittest discover -s tests
"""
from __future__ import annotations

import importlib.util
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
            # The command Toolkit 03's orchestration guide prints for checking a task order.
            result = subprocess.run(
                [sys.executable, "../04-ai-assisted-systems-engineering-handbook/tools/template_check.py", "--help"],
                cwd=Path(tmp) / "03-autonomous-agent-specification-evaluation-toolkit",
                capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
