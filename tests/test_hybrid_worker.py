import unittest

from proton.orchestration.hybrid import HybridWorker


class HybridWorkerTests(unittest.TestCase):
    def test_three_execution_slots_use_local_and_review_synthesis_use_online(self):
        local_calls = []
        online_calls = []

        def local(role, task, context):
            local_calls.append(role)
            return "resultado local"

        def online(role, task, context):
            online_calls.append(role)
            return "resultado online"

        worker = HybridWorker(online=online, local=local)
        for role in ("agent-1", "agent-2", "agent-3",
                     "analyst-1", "analyst-2", "analyst-3",
                     "converser-1", "converser-2", "converser-3"):
            worker(role, "tarefa", {})

        self.assertEqual(local_calls, ["agent-1", "agent-2", "agent-3"])
        self.assertEqual(len(online_calls), 6)

    def test_local_failure_falls_back_to_online(self):
        online_calls = []

        def local(role, task, context):
            return ""

        def online(role, task, context):
            online_calls.append(role)
            return "fallback"

        worker = HybridWorker(online=online, local=local)
        self.assertEqual(worker("agent-1", "tarefa", {}), "fallback")
        self.assertEqual(online_calls, ["agent-1"])


if __name__ == "__main__":
    unittest.main()
