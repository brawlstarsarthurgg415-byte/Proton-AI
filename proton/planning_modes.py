"""Effort modes and user-selectable planning strategies."""
from __future__ import annotations

from dataclasses import dataclass
import json
import re

MODES = ("fraco", "normal", "medio", "alto", "max")
MODE_EFFORT = dict(zip(MODES, range(1, 6)))

@dataclass(frozen=True)
class Strategy:
    number: int
    title: str
    description: str
    prompt: str

def normalize_mode(value: str) -> str:
    aliases = {"fraco": "fraco", "leve": "fraco", "normal": "normal",
               "medio": "medio", "médio": "medio", "alto": "alto",
               "max": "max", "máximo": "max", "maximum": "max"}
    key = value.strip().casefold()
    if key not in aliases:
        raise ValueError("Modo inválido. Escolha: fraco, normal, medio, alto ou max.")
    return aliases[key]

def strategies(goal: str, worker=None) -> tuple[Strategy, Strategy, Strategy]:
    original = goal.strip()
    if worker is not None:
        request = (
            "Crie exatamente três planos diferentes para a tarefa original. Cada plano deve ter título, "
            "descrição curta e passos concretos; diferencie a estratégia, não apenas a redação. "
            'Retorne somente JSON: {"plans":[{"title":"...","description":"...","steps":["..."]}, ...]}. '
            "Não execute nada. Pedido original: " + original
        )
        try:
            raw = worker("plan-generator", request, {"original_message": original})
            candidate = str(raw).strip()
            start_json, end_json = candidate.find("{"), candidate.rfind("}")
            payload = json.loads(candidate[start_json:end_json + 1]) if start_json >= 0 and end_json > start_json else {}
            plans = payload.get("plans", [])
            if isinstance(plans, list) and len(plans) == 3:
                generated = []
                for index, item in enumerate(plans, 1):
                    if not isinstance(item, dict):
                        raise ValueError("Plano gerado inválido.")
                    title = str(item.get("title", f"Plano {index}")).strip()
                    description = str(item.get("description", "")).strip()
                    steps = item.get("steps", "")
                    if isinstance(steps, list):
                        steps = "\n".join(str(step) for step in steps)
                    prompt = (
                        f"Atue como especialista sênior. Estratégia: {title}.\n"
                        f"{description}\nEtapas:\n{steps}\nPedido original: {original}"
                    )
                    generated.append(Strategy(index, title[:90], description[:240], prompt))
                return tuple(generated)
        except (OSError, RuntimeError, ValueError, TypeError, json.JSONDecodeError):
            pass
    return (
        Strategy(1, "Direto e incremental", "Faz a menor mudança funcional, validando cada etapa.",
                 "Atue como engenheiro sênior pragmático. Preserve a arquitetura existente. Divida em passos pequenos, implemente primeiro o caminho mínimo e valide cada passo. Pedido original: " + original),
        Strategy(2, "Pesquisa e arquitetura", "Investiga alternativas e escolhe a solução mais sustentável.",
                 "Atue como arquiteto sênior. Pesquise documentação primária, compare alternativas, registre fontes e riscos, proponha arquitetura antes de implementar. Pedido original: " + original),
        Strategy(3, "Robusto e orientado a testes", "Prioriza confiabilidade, casos extremos e regressões.",
                 "Atue como engenheiro sênior de qualidade e implementação. Defina critérios de aceitação, casos extremos, testes automatizados e rollback. Implemente com foco em confiabilidade. Pedido original: " + original),
    )

def selected_strategy_prompt(goal: str, selected: list[int], custom: str = "",
                            available_strategies: tuple[Strategy, ...] | None = None) -> str:
    options = {item.number: item for item in (available_strategies or strategies(goal))}
    chosen = [options[n] for n in selected if n in options]
    if 4 in selected:
        if not custom.strip():
            raise ValueError("O plano personalizado precisa de uma instrução.")
        chosen.append(Strategy(4, "Personalizado", custom.strip(), custom.strip()))
    if not chosen:
        raise ValueError("Selecione pelo menos um plano (1, 2, 3 ou 4).")
    return (
        "MENSAGEM ORIGINAL DO USUÁRIO (preservar integralmente):\n" + goal.strip()
        + "\n\nESTRATÉGIAS SELECIONADAS:\n"
        + "\n\n".join(f"{item.number}. {item.title}: {item.prompt}" for item in chosen)
        + "\n\nCombine as estratégias sem perder requisitos. Se houver conflito, explique e peça decisão. "
          "Não execute ações fora do workspace isolado sem autorização explícita."
    )
