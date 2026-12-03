"""Run the protected-path hook from HOOKS_AS_ENFORCEMENT.md against harmless fixtures.

The hook is taken from the guide itself, so the published example is what gets tested.
Run from the repository root: python -m unittest discover -s tests
"""
from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUIDE = ROOT / "04-ai-assisted-systems-engineering-handbook" / "HOOKS_AS_ENFORCEMENT.md"
PROJECT = "C:/work/project"


def hook_source() -> str:
    text = GUIDE.read_text(encoding="utf-8")
    section = text[text.index("## 5. Example"):]
    return re.search(r"```python\n(.*?)```", section, re.DOTALL).group(1)


class ProtectedPathHookTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.tmp = tempfile.TemporaryDirectory()
        cls.hook = Path(cls.tmp.name) / "protect_paths.py"
        cls.hook.write_text(hook_source(), encoding="utf-8")

    @classmethod
    def tearDownClass(cls) -> None:
        cls.tmp.cleanup()

    def run_hook(self, payload, project_dir: str | None = PROJECT) -> int:
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
        if project_dir:
            env["CLAUDE_PROJECT_DIR"] = project_dir
        data = payload if isinstance(payload, str) else json.dumps(payload)
        result = subprocess.run(
            [sys.executable, str(self.hook)], input=data, capture_output=True, text=True, env=env
        )
        return result.returncode

    def edit(self, path: str, cwd: str = PROJECT) -> dict:
        return {"tool_name": "Edit", "cwd": cwd, "tool_input": {"file_path": path}}

    def test_ordinary_edit_is_allowed(self) -> None:
        self.assertEqual(self.run_hook(self.edit(f"{PROJECT}/src/app.py")), 0)

    def test_other_tools_are_left_alone(self) -> None:
        self.assertEqual(self.run_hook({"tool_name": "Read", "tool_input": {"file_path": f"{PROJECT}/.env"}}), 0)

    def test_protected_path_is_blocked(self) -> None:
        self.assertEqual(self.run_hook(self.edit(f"{PROJECT}/config/production/db.yaml")), 2)

    def test_blocked_from_a_subfolder(self) -> None:
        payload = self.edit(f"{PROJECT}/config/production/db.yaml", cwd=f"{PROJECT}/src")
        self.assertEqual(self.run_hook(payload), 2)

    def test_dot_dot_path_is_blocked(self) -> None:
        self.assertEqual(self.run_hook(self.edit(f"{PROJECT}/src/../config/production/db.yaml")), 2)

    def test_windows_separators_are_blocked(self) -> None:
        payload = self.edit("C:\\work\\project\\config\\production\\db.yaml", cwd="C:\\work\\project")
        self.assertEqual(self.run_hook(payload, project_dir="C:\\work\\project"), 2)

    def test_secret_file_names_are_blocked_anywhere(self) -> None:
        self.assertEqual(self.run_hook(self.edit("D:/elsewhere/.env.local")), 2)
        self.assertEqual(self.run_hook(self.edit(f"{PROJECT}/certs/server.pem")), 2)

    def test_falls_back_to_cwd_without_project_dir(self) -> None:
        payload = self.edit(f"{PROJECT}/migrations/applied/0001.sql")
        self.assertEqual(self.run_hook(payload, project_dir=None), 2)

    def test_unreadable_input_fails_closed(self) -> None:
        self.assertEqual(self.run_hook("not json"), 2)
        self.assertEqual(self.run_hook("[1, 2]"), 2)

    def test_write_without_a_path_fails_closed(self) -> None:
        self.assertEqual(self.run_hook({"tool_name": "Write", "tool_input": {}}), 2)


if __name__ == "__main__":
    unittest.main()
