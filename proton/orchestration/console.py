"""Human-readable task plan output for the Proton terminal."""
from __future__ import annotations

from .pipeline import TaskReport


def format_task_plan(report: TaskReport) -> str:
    plan = report.plan
    budget = plan.budget
    lines = [
        "╭─ PLANO MULTIAGENTE PROTON ─────────────────────",
        f"│ Objetivo: {plan.goal}",
        f"│ Esforço: {plan.effort}/5 ({budget.profile})",
        f"│ CPU lógica: {budget.cpu_workers} trabalhador(es)",
        f"│ RAM lógica: {budget.ram_budget_mb} MB",
        f"│ GPU lógica: {budget.gpu_budget_mb} MB",
        f"│ Paralelismo máximo sugerido: {budget.parallel_workers}",
        "├─ EXECUÇÃO",
    ]
    lines.extend(f"│ {index}. {role}" for index, role in enumerate(plan.agent_assignments, 1))
    lines.append("├─ ANÁLISE")
    lines.extend(f"│ {index}. {role}" for index, role in enumerate(plan.analyst_assignments, 1))
    lines.append("├─ SÍNTESE")
    lines.extend(f"│ {index}. {role}" for index, role in enumerate(plan.conversation_assignments, 1))
    lines.append("├─ VERIFICAÇÃO")
    lines.extend(f"│ • {step}" for step in plan.verification_steps)
    lines.extend([
        "├─ LIMITES",
        f"│ {budget.explanation}",
        "│ Os nove papéis são funções planejadas; sem adaptador de modelo, não são nove IAs independentes.",
        "╰───────────────────────────────────────────────",
    ])
    return "\\n".join(lines)
