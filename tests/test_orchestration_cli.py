import unittest

from proton.orchestration import OrchestrationPipeline, ResourceAllocator, SystemResources
from proton.orchestration.console import format_task_plan


class TaskPlanConsoleTests(unittest.TestCase):
    def test_plan_output_shows_all_nine_roles_and_limits(self):
        pipeline = OrchestrationPipeline(
            allocator=ResourceAllocator(SystemResources(8, 16000, False, 0))
        )
        report = pipeline.run("implemente uma ferramenta e teste do zero")
        output = format_task_plan(report)
        self.assertIn("PLANO MULTIAGENTE PROTON", output)
        self.assertIn("agent-1", output)
        self.assertIn("analyst-3", output)
        self.assertIn("converser-2", output)
        self.assertIn("não são nove IAs independentes", output)
        self.assertIn("GPU lógica: 0 MB", output)


if __name__ == "__main__":
    unittest.main()
