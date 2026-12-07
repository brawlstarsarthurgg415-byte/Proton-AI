"""Tests for versioned workspace backups and restoration."""
import tempfile
import unittest
from pathlib import Path

from proton.agent_tools import Workspace


class WorkspaceBackupTests(unittest.TestCase):
    def test_each_edit_keeps_a_backup_and_restore_recovers_previous_content(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Workspace(temp)
            workspace.write_file("sample.txt", "version one\n")
            workspace.write_file("sample.txt", "version two\n")
            backups = list((Path(temp) / ".proton-backups").glob("*.bak"))
            self.assertEqual(len(backups), 1)
            workspace.write_file("sample.txt", "version three\n")
            backups = list((Path(temp) / ".proton-backups").glob("*.bak"))
            self.assertEqual(len(backups), 2)

            restored, diff = workspace.restore_latest_backup("sample.txt")
            self.assertEqual(restored.read_text(encoding="utf-8"), "version two\n")
            self.assertIn("restaurado", diff)
            self.assertEqual(len(list((Path(temp) / ".proton-backups").glob("*.bak"))), 3)

    def test_restore_without_backup_fails_without_changing_file(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Workspace(temp)
            path = Path(temp) / "sample.txt"
            path.write_text("keep me", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Nenhum backup"):
                workspace.restore_latest_backup("sample.txt")
            self.assertEqual(path.read_text(encoding="utf-8"), "keep me")

    def test_restore_rejects_paths_outside_workspace(self):
        with tempfile.TemporaryDirectory() as temp:
            workspace = Workspace(temp)
            with self.assertRaises(ValueError):
                workspace.restore_latest_backup("../outside.txt")


if __name__ == "__main__":
    unittest.main()
