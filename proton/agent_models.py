"""Per-agent model routing and isolated private memories."""
from __future__ import annotations

import re
import threading
from typing import Any

from .memory import Memory, agent_memory_path
from .providers.ninerouter import NineRouterConfig, NineRouterWorker

AGENT_PROFILES: dict[str, dict[str, str]] = {
    "agent-1": {"name": "Research", "specialty": "pesquisa, fontes e recuperação de conhecimento", "speed": "balanced"},
    "agent-2": {"name": "Coder", "specialty": "programação, depuração e arquitetura de software", "speed": "deep"},
    "agent-3": {"name": "Reasoner", "specialty": "lógica, matemática e resolução de problemas", "speed": "deep"},
    "agent-4": {"name": "Fast", "specialty": "triagem e respostas rápidas", "speed": "fast"},
    "analyst-1": {"name": "FactChecker", "specialty": "checagem de fatos, fontes e contradições", "speed": "balanced"},
    "analyst-2": {"name": "Critic", "specialty": "revisão crítica, lacunas e qualidade", "speed": "deep"},
    "analyst-3": {"name": "SafetyReviewer", "specialty": "privacidade, segurança e riscos", "speed": "balanced"},
    "converser-1": {"name": "Synthesizer", "specialty": "síntese e resposta final", "speed": "balanced"},
    "converser-2": {"name": "Explainer", "specialty": "clareza, didática e exemplos", "speed": "fast"},
    "converser-3": {"name": "Editor", "specialty": "concisão, consistência e estilo", "speed": "fast"},
}

_MODEL_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{0,159}$")


def validate_model_id(model: str) -> str:
    value = str(model).strip()
    if value.casefold() in {"", "auto", "default"}:
        return "auto"
    if not _MODEL_ID.fullmatch(value):
        raise ValueError("ID de modelo inválido. Use o identificador do modelo no provedor, sem URL ou chave.")
    return value


class AgentModelRouter:
    """Routes each role to its configured model and isolated persistent memory."""

    def __init__(self, provider: dict[str, Any], agent_models: dict[str, str] | None = None):
        if not provider.get("api_key"):
            raise ValueError("O 9Router não tem chave configurada.")
        self.base_url = str(provider.get("base_url", "http://127.0.0.1:20128/v1")).rstrip("/")
        self.api_key = str(provider["api_key"])
        self.default_model = validate_model_id(str(provider.get("model", "auto")))
        self.agent_models = {
            role: validate_model_id(model)
            for role, model in (agent_models or {}).items()
            if role in AGENT_PROFILES
        }
        self._workers: dict[str, NineRouterWorker] = {}
        self._lock = threading.Lock()

    def model_for(self, role: str) -> str:
        return self.agent_models.get(role, "auto") or "auto"

    def _worker_for(self, model: str) -> NineRouterWorker:
        selected = self.default_model if model == "auto" else model
        with self._lock:
            worker = self._workers.get(selected)
            if worker is None:
                worker = NineRouterWorker(NineRouterConfig(
                    base_url=self.base_url, api_key=self.api_key, model=selected,
                ))
                self._workers[selected] = worker
            return worker

    def __call__(self, role: str, task: str, context: dict[str, Any]) -> str:
        profile = AGENT_PROFILES.get(role, {
            "name": role, "specialty": "assistência geral", "speed": "balanced",
        })
        memory = Memory(agent_memory_path(role))
        query = str(context.get("original_message", task))
        private_lessons = memory.search(query, limit=5)
        agent_context = dict(context)
        agent_context["agent_profile"] = dict(profile)
        agent_context["agent_private_memory"] = private_lessons
        agent_context["memory_policy"] = (
            "Esta memória é privada e pertence somente a este agente. "
            "Use como experiência contextual, não como prova; não a compartilhe com outros agentes."
        )
        profile_task = (
            f"PERFIL DO AGENTE: {profile['name']}\n"
            f"ESPECIALIDADE: {profile['specialty']}\n"
            f"ESTILO DE VELOCIDADE: {profile['speed']}\n\n{task}"
        )
        answer = self._worker_for(self.model_for(role))(role, profile_task, agent_context)
        if answer.strip():
            memory.add(
                f"Tarefa: {query[:700]}\nResultado/experiência: {answer[:1800]}",
                source="agent-experience",
                max_items=120,
            )
        return answer


def render_agent_roster(provider: dict[str, Any], agent_models: dict[str, str] | None = None) -> str:
    configured = agent_models or {}
    lines = ["GRUPO PROTON — modelos e memórias privadas"]
    for role, profile in AGENT_PROFILES.items():
        selected = configured.get(role, "auto") or "auto"
        model = provider.get("model", "auto") if selected == "auto" else selected
        lines.append(
            f"{role:12} | {profile['name']:14} | {profile['specialty']} | modelo: {model}"
        )
        lines.append(f"{'':12} | memória: {agent_memory_path(role)}")
    lines.append("Cada agente tem memória isolada. Modelo 'auto' usa o modelo padrão do 9Router.")
    return "\n".join(lines)
