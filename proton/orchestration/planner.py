"""Task decomposition and route planning."""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

from .resources import ResourceBudget


@dataclass(frozen=True)
class TaskPlan:
    goal: str
    effort: int
    route: tuple[str, ...]
    agent_assignments: tuple[str, ...]
    analyst_assignments: tuple[str, ...]
    conversation_assignments: tuple[str, ...]
    verification_steps: tuple[str, ...]
    budget: ResourceBudget
    notes: tuple[str, ...] = field(default_factory=tuple)

    def to_dict(self) -> dict:
        result = asdict(self)
        result["budget"] = self.budget.to_dict()
        return result


class TaskPlanner:
    """Produces a transparent plan; it does not claim to know every domain."""

    AGENTS = ("agent-1", "agent-2", "agent-3")
    ANALYSTS = ("analyst-1", "analyst-2", "analyst-3")
    CONVERSERS = ("converser-1", "converser-2", "converser-3")

    def plan(self, goal: str, budget: ResourceBudget, agent_count: int = 3) -> TaskPlan:
        if not goal.strip():
            raise ValueError("A tarefa não pode estar vazia.")
        route = (
            "classificar_esforco",
            "alocar_recursos",
            "planejar_etapas",
            "executar_agentes",
            "analisar_resultados",
            "sintetizar_resposta",
            "auditoria_final",
            "testes",
            "relatorio",
        )
        verification = (
            "Confirmar que cada requisito do pedido foi coberto.",
            "Inspecionar alterações e resultados de cada agente.",
            "Executar testes relevantes e registrar códigos de saída.",
            "Verificar regressões, segurança e efeitos colaterais.",
            "Não declarar sucesso se algum teste obrigatório falhar.",
        )
        notes = (
            "O planejador gera uma rota explícita e pode ser substituído por um adaptador de modelo.",
            "Os nove papéis são slots de trabalho; paralelismo real depende do executor e do orçamento.",
        )
        agent_count = max(3, min(4, int(agent_count)))
        agents = self.AGENTS + (("agent-4",) if agent_count == 4 else ())
        return TaskPlan(
            goal=goal.strip(),
            effort=budget.effort,
            route=route,
            agent_assignments=agents,
            analyst_assignments=self.ANALYSTS,
            conversation_assignments=self.CONVERSERS,
            verification_steps=verification,
            budget=budget,
            notes=notes,
        )
