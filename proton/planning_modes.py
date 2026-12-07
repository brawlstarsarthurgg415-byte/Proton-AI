"""Effort modes and user-selectable planning strategies."""
from __future__ import annotations

from dataclasses import dataclass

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

def strategies(goal: str) -> tuple[Strategy, Strategy, Strategy]:
    original = goal.strip()
    return (
        Strategy(1, "Direto e incremental", "Faz a menor mudança funcional, validando cada etapa.",
                 "Atue como engenheiro sênior pragmático. Preserve a arquitetura existente. Divida em passos pequenos, implemente primeiro o caminho mínimo e valide cada passo. Pedido original: " + original),
        Strategy(2, "Pesquisa e arquitetura", "Investiga alternativas e escolhe a solução mais sustentável.",
                 "Atue como arquiteto sênior. Pesquise documentação primária, compare alternativas, registre fontes e riscos, proponha arquitetura antes de implementar. Pedido original: " + original),
        Strategy(3, "Robusto e orientado a testes", "Prioriza confiabilidade, casos extremos e regressões.",
                 "Atue como engenheiro sênior de qualidade e implementação. Defina critérios de aceitação, casos extremos, testes automatizados e rollback. Implemente com foco em confiabilidade. Pedido original: " + original),
    )

def selected_strategy_prompt(goal: str, selected: list[int], custom: str = "") -> str:
    options = {item.number: item for item in strategies(goal)}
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
