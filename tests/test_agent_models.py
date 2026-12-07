import tempfile
import unittest
from pathlib import Path

from proton.agent_models import AGENT_PROFILES, validate_model_id
from proton.memory import DEFAULT_PATH, Memory, agent_memory_path


class AgentModelTests(unittest.TestCase):
    def test_model_id_validation(self):
        self.assertEqual(validate_model_id("auto"), "auto")
        self.assertEqual(validate_model_id("provider/model-name"), "provider/model-name")
        with self.assertRaises(ValueError):
            validate_model_id("https://example.com/model")

    def test_each_agent_has_a_distinct_private_memory_file(self):
        paths = [agent_memory_path(role) for role in AGENT_PROFILES]
        self.assertEqual(len(paths), len(set(paths)))
        self.assertTrue(all("memory" in path.parts and "agents" in path.parts for path in paths))

    def test_user_memory_is_inside_private_proton_data(self):
        self.assertTrue(str(DEFAULT_PATH).endswith(".local/share/proton/memory/private.json"))

    def test_memory_keeps_recent_agent_experiences_when_capped(self):
        with tempfile.TemporaryDirectory() as directory:
            memory = Memory(Path(directory) / "agent.json")
            for index in range(5):
                memory.add(f"experiência {index}", source="agent-experience", max_items=3)
            self.assertEqual(len(memory.all()), 3)
            self.assertIn("experiência 4", memory.all()[-1]["text"])


if __name__ == "__main__":
    unittest.main()
