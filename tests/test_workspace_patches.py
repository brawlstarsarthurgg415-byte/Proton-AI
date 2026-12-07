import tempfile
import unittest
from pathlib import Path

from proton.agent_tools import Workspace


class WorkspacePatchTests(unittest.TestCase):
    def test_preview_does_not_modify_file(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "app.py"
            target.write_text("old value\n", encoding="utf-8")
            workspace = Workspace(root)
            preview = workspace.preview_write_file("app.py", "new value\n")
            self.assertIn("-old value", preview)
            self.assertIn("+new value", preview)
            self.assertEqual(target.read_text(encoding="utf-8"), "old value\n")

    def test_apply_creates_backup_and_returns_diff(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "app.py"
            target.write_text("old value\n", encoding="utf-8")
            workspace = Workspace(root)
            saved, diff = workspace.apply_proposed_write(
                "app.py", "new value\n", "old value\n"
            )
            self.assertEqual(saved, target)
            self.assertEqual(target.read_text(encoding="utf-8"), "new value\n")
            self.assertIn("+new value", diff)
            self.assertTrue((root / ".proton-backups").is_dir())

    def test_stale_proposal_is_rejected_without_overwrite(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            target = root / "app.py"
            target.write_text("first\n", encoding="utf-8")
            workspace = Workspace(root)
            workspace.preview_write_file("app.py", "proposed\n")
            target.write_text("changed elsewhere\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "mudou desde a prévia"):
                workspace.apply_proposed_write("app.py", "proposed\n", "first\n")
            self.assertEqual(target.read_text(encoding="utf-8"), "changed elsewhere\n")

    def test_new_file_requires_absent_snapshot(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            workspace = Workspace(root)
            workspace.apply_proposed_write("new.txt", "hello\n", None)
            self.assertEqual((root / "new.txt").read_text(encoding="utf-8"), "hello\n")


if __name__ == "__main__":
    unittest.main()
