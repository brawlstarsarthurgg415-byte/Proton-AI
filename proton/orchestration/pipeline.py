"""Auditable multi-role pipeline with injectable worker adapters."""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict, dataclass, field
from typing import Callable, Protocol

from .planner import TaskPlan, TaskPlanner
from .resources import ResourceAllocator


class Worker(Protocol):
    def __call__(self, role: str, task: str, context: dict) -> str: ...


@dataclass
class TaskReport:
    plan: TaskPlan
    agent_outputs: dict[str, str] = field(default_factory=dict)
    analyst_outputs: dict[str, str] = field(default_factory=dict)
    conversation_outputs: dict[str, str] = field(default_factory=dict)
    final_answer: str = ""
    checks: dict[str, bool] = field(default_factory=dict)
    status: str = "planned"

    def to_dict(self) -> dict:
        return {
            "plan": self.plan.to_dict(),
            "agent_outputs": dict(self.agent_outputs),
            "analyst_outputs": dict(self.analyst_outputs),
            "conversation_outputs": dict(self.conversation_outputs),
            "final_answer": self.final_answer,
            "checks": dict(self.checks),
            "status": self.status,
        }


class OrchestrationPipeline:
    """Coordinates 3 execution agents, 3 reviewers and 3 response synthesizers.

    The default worker is intentionally a transparent placeholder. Connect a
    local model or another approved provider by injecting a Worker callable.
    """

    def __init__(
        self,
        worker: Worker | None = None,
        allocator: ResourceAllocator | None = None,
        planner: TaskPlanner | None = None,
    ) -> None:
        self.worker = worker
        self.allocator = allocator or ResourceAllocator()
        self.planner = planner or TaskPlanner()

    def _call(self, role: str, task: str, context: dict) -> str:
        if self.worker is None:
            return (
                f"[{role}] Aguardando adaptador de modelo. "
                "O plano foi criado, mas nenhuma execução inteligente foi simulada."
            )
        return str(self.worker(role, task, context)).strip()

    def run(self, goal: str, effort: int | None = None, conversation_history: list[dict[str, str]] | None = None, environment_context: dict | None = None) -> TaskReport:
        budget = self.allocator.allocate(goal, effort=effort)
        plan = self.planner.plan(goal, budget)
        report = TaskReport(plan=plan, status="executing")
        shared = {
            "plan": plan.to_dict(),
            "outputs": report.agent_outputs,
            "conversation_history": list(conversation_history or [])[-12:],
            "environment_context": dict(environment_context or {}),
            "persona": (
                "Proton: português brasileiro informal, direto e natural. Ajuste o tom ao contexto; "
                "se o usuário estiver irritado, não ria nem use bordões. Se houver provocações repetidas, "
                "pode responder com irritação e palavrões moderados, mantendo segurança. A irritação "
                "persiste até um pedido de desculpas claro. Isso é personalidade simulada, não emoção real."
            ),
        }
        # Run each stage concurrently, capped at three to protect phones
        # and avoid flooding a local proxy/provider with nine requests.
        workers = max(1, min(3, plan.budget.parallel_workers))

        def run_group(roles: tuple[str, ...], task: str, context: dict) -> dict[str, str]:
            with ThreadPoolExecutor(max_workers=min(workers, len(roles) or 1)) as pool:
                outputs = list(pool.map(lambda role: self._call(role, task, context), roles))
            return dict(zip(roles, outputs))

        report.agent_outputs = run_group(plan.agent_assignments, goal, shared)
        review_context = {**shared, "agent_outputs": dict(report.agent_outputs)}
        report.analyst_outputs = run_group(
            plan.analyst_assignments,
            "Revise criticamente os resultados dos três agentes. Aponte o que está correto, "
            "o que está sem evidência, erros, riscos e testes necessários. Não repita o pedido.",
            review_context,
        )

        synthesis_context = {
            **review_context,
            "analyst_outputs": dict(report.analyst_outputs),
        }
        report.conversation_outputs = run_group(
            plan.conversation_assignments,
            "Responda como o Proton no chat normal: português brasileiro informal, natural e direto. "
            "Use o histórico e a persona recebidos; mantenha o estado emocional coerente e não use bordões repetitivos. "
            "Sintetize os resultados dos agentes e as críticas dos analistas; responda ao objetivo "
            "original, destaque incertezas e não invente ações ou testes que não ocorreram.",
            synthesis_context,
        )

        all_outputs = (
            list(report.agent_outputs.values())
            + list(report.analyst_outputs.values())
            + list(report.conversation_outputs.values())
        )
        placeholder = self.worker is None
        report.checks = {
            "three_agents_ran": len(report.agent_outputs) == 3,
            "three_analysts_ran": len(report.analyst_outputs) == 3,
            "three_conversers_ran": len(report.conversation_outputs) == 3,
            "worker_adapter_connected": not placeholder,
            "all_roles_returned_output": len(all_outputs) == 9 and all(bool(x) for x in all_outputs),
        }
        report.final_answer = (
            report.conversation_outputs.get("converser-1", "")
            if not placeholder else
            "Planejamento concluído. Para executar tarefas de verdade, conecte um adaptador de modelo local."
        )
        report.status = "needs_model_adapter" if placeholder else (
            "review_required" if not all(report.checks.values()) else "completed"
        )
        return report
