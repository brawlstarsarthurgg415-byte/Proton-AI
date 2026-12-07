import unittest

from proton.orchestration import (
    OrchestrationPipeline, ResourceAllocator, SystemResources, TaskPlanner,
)


class ResourceAllocatorTests(unittest.TestCase):
    def test_effort_increases_for_complex_tasks(self):
        allocator = ResourceAllocator(SystemResources(cpu_cores=8, ram_mb=16000))
        self.assertLess(
            allocator.allocate("resuma este texto").effort,
            allocator.allocate("implemente uma arquitetura completa do zero").effort,
        )

    def test_storage_is_not_a_resource_dimension(self):
        budget = ResourceAllocator(SystemResources(4, 8000, False, 0)).allocate("crie um programa")
        self.assertEqual(budget.gpu_budget_mb, 0)
        self.assertEqual(budget.ram_budget_mb, 2720)
        self.assertIn("Armazenamento não é particionado", budget.explanation)

    def test_gpu_budget_only_when_detected(self):
        no_gpu = ResourceAllocator(SystemResources(8, 16000, False, 0)).allocate("treine um modelo")
        with_gpu = ResourceAllocator(SystemResources(8, 16000, True, 12000)).allocate("treine um modelo")
        self.assertEqual(no_gpu.gpu_budget_mb, 0)
        self.assertGreater(with_gpu.gpu_budget_mb, 0)


class PipelineTests(unittest.TestCase):
    def test_online_plan_can_assign_four_execution_agents(self):
        allocator = ResourceAllocator(SystemResources(8, 16000))
        budget = allocator.allocate("pesquise e implemente", effort=4)
        plan = TaskPlanner().plan("pesquise e implemente", budget, agent_count=4)
        self.assertEqual(len(plan.agent_assignments), 4)
        self.assertIn("agent-4", plan.agent_assignments)

    def test_plan_has_three_roles_in_each_group(self):
        allocator = ResourceAllocator(SystemResources(8, 16000))
        plan = TaskPlanner().plan("crie um aplicativo", allocator.allocate("crie um aplicativo"))
        self.assertEqual(len(plan.agent_assignments), 3)
        self.assertEqual(len(plan.analyst_assignments), 3)
        self.assertEqual(len(plan.conversation_assignments), 3)
        self.assertIn("auditoria_final", plan.route)
        self.assertIn("testes", plan.route)

    def test_without_model_adapter_does_not_claim_execution(self):
        report = OrchestrationPipeline(
            allocator=ResourceAllocator(SystemResources(4, 8000))
        ).run("implemente uma ferramenta")
        self.assertEqual(report.status, "needs_model_adapter")
        self.assertFalse(report.checks["worker_adapter_connected"])
        self.assertIn("conecte um adaptador", report.final_answer)

    def test_injected_worker_runs_all_nine_slots_and_reviews(self):
        calls = []
        def worker(role, task, context):
            calls.append(role)
            return f"{role}: revisado"
        report = OrchestrationPipeline(
            worker=worker,
            allocator=ResourceAllocator(SystemResources(8, 16000)),
        ).run("implemente e teste uma ferramenta")
        self.assertEqual(len(calls), 9)
        self.assertTrue(report.checks["all_roles_returned_output"])
        self.assertEqual(report.status, "completed")


    def test_pipeline_emits_agent_analyst_and_synthesis_progress(self):
        stages = []
        def worker(role, task, context):
            return f"{role}: resultado"
        report = OrchestrationPipeline(
            worker=worker,
            allocator=ResourceAllocator(SystemResources(8, 16000)),
        ).run("explique um conceito", progress=stages.append)
        self.assertEqual(stages, ["agents", "analysts", "synthesis"])
        self.assertEqual(report.status, "completed")

    def test_max_mode_repeats_full_analyst_review_three_times(self):
        calls = []
        def worker(role, task, context):
            calls.append((role, task, context))
            return f"{role}: evidência verificada"
        report = OrchestrationPipeline(
            worker=worker,
            allocator=ResourceAllocator(SystemResources(8, 16000)),
        ).run("auditoria completa de segurança", effort=5)
        analyst_calls = [item for item in calls if item[0].startswith("analyst-")]
        self.assertEqual(len(analyst_calls), 9)
        self.assertTrue(all("PEDIDO ORIGINAL" not in task or "auditoria completa" in task for _, task, _ in calls))
        self.assertEqual(report.status, "completed")
        self.assertEqual(len(report.analyst_outputs), 9)

    def test_conversation_history_and_persona_reach_all_agent_roles(self):
        seen = []
        history = [
            {"role": "user", "content": "vai tomar no cu"},
            {"role": "assistant", "content": "Também não precisa disso, porra."},
        ]

        def worker(role, task, context):
            seen.append((role, context))
            return f"{role}: análise em português"

        OrchestrationPipeline(
            worker=worker,
            allocator=ResourceAllocator(SystemResources(8, 16000)),
        ).run("oi", conversation_history=history)

        self.assertEqual(len(seen), 9)
        for _, context in seen:
            self.assertEqual(context["conversation_history"], history)
            self.assertIn("português brasileiro informal", context["persona"])
            self.assertIn("irritação", context["persona"])


if __name__ == "__main__":
    unittest.main()
