"""Tests for project onboarding and diagnostics."""
import tempfile
import unittest
from pathlib import Path

from proton.agent_tools import Workspace
from proton.project_context import diagnose_workspace, render_project_instructions


class ProjectContextTests(unittest.TestCase):
    def test_init_detects_stack_and_scripts_without_running_them(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "package.json").write_text(
                '{"scripts":{"test":"node test.js","build":"vite build"}}',
                encoding="utf-8",
            )
            (root / "README.md").write_text("# Demo project\nLocal demo.", encoding="utf-8")
            (root / "src").mkdir()
            (root / "src" / "main.js").write_text("export {}", encoding="utf-8")
            result = render_project_instructions(Workspace(root))
            self.assertIn("Node.js", result)
            self.assertIn("npm run test", result)
            self.assertIn("src/main.js", result)
            self.assertIn("Local demo.", result)
            self.assertIn("Peça autorização", result)

    def test_init_excludes_secrets_and_dependency_folders(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / ".env").write_text("TOKEN=secret", encoding="utf-8")
            (root / "node_modules").mkdir()
            (root / "node_modules" / "hidden.js").write_text("secret", encoding="utf-8")
            result = render_project_instructions(Workspace(root))
            self.assertNotIn("TOKEN=secret", result)
            self.assertNotIn("hidden.js", result)

    def test_doctor_is_read_only_and_reports_tests(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "tests").mkdir()
            results = diagnose_workspace(Workspace(root))
            self.assertIn(("Testes", "pasta encontrada"), results)
            self.assertTrue(any(label == "Limites de caminho" for label, _ in results))


if __name__ == "__main__":
    unittest.main()
