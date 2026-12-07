import json
import tempfile
import unittest
from pathlib import Path

from proton.agent_tools import Workspace
from proton.tool_runtime import AgentToolRuntime


class ToolRuntimeTests(unittest.TestCase):
    def test_command_tool_requires_explicit_approval(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Workspace(directory)
            calls = []
            responses = [
                json.dumps({"tool": "run_command", "arguments": {"command": "pwd"}}),
                "Tarefa concluída sem executar o comando.",
            ]
            def worker(role, task, context):
                calls.append((role, context))
                return responses.pop(0)
            runtime = AgentToolRuntime(worker, workspace, lambda name, question: False)
            result = runtime("agent-1", "verifique o workspace", {"original_message": "verifique"})
            self.assertIn("Tarefa concluída", result)
            self.assertEqual(len(calls), 2)
            self.assertFalse(list(Path(directory).iterdir()))

    def test_unknown_tool_is_not_executed(self):
        with tempfile.TemporaryDirectory() as directory:
            workspace = Workspace(directory)
            runtime = AgentToolRuntime(
                lambda role, task, context: json.dumps({"tool": "delete_everything", "arguments": {}}),
                workspace, lambda name, question: True,
            )
            result = runtime("agent-1", "tarefa", {})
            self.assertIn("ferramenta inválida", result)


if __name__ == "__main__":
    unittest.main()
