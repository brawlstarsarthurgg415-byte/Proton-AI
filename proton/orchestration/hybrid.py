"""Hybrid local + 9Router worker for the nine orchestration roles."""
from __future__ import annotations

from typing import Any, Callable

from ..providers.ninerouter import NineRouterWorker


class HybridWorker:
    """Use the experimental local checkpoint for the three execution slots.

    Review and synthesis roles use 9Router. If local inference is unavailable,
    execution slots fall back to 9Router rather than pretending they ran locally.
    """

    LOCAL_ROLES = {"agent-1", "agent-2", "agent-3"}

    def __init__(self, online: NineRouterWorker,
                 local: Callable[[str, str, dict[str, Any]], str] | None = None) -> None:
        self.online = online
        self.local = local

    def __call__(self, role: str, task: str, context: dict[str, Any]) -> str:
        if role in self.LOCAL_ROLES and self.local is not None:
            try:
                result = self.local(role, task, context)
                if result and result.strip():
                    candidate = result.strip()
                    # The tiny experimental checkpoint often echoes its prompt/JSON.
                    # Treat that as unavailable and use the configured online worker.
                    looks_like_echo = (
                        candidate.startswith("{") or candidate.startswith("[")
                        or '"task"' in candidate[:500]
                        or task[:80].casefold() in candidate[:300].casefold()
                    )
                    if not looks_like_echo:
                        return candidate
            except (ImportError, OSError, RuntimeError, ValueError, KeyError):
                pass
        return self.online(role, task, context)


def experimental_local_worker(role: str, task: str, context: dict[str, Any]) -> str:
    """Call Proton's small local checkpoint; returns empty when unavailable."""
    from .generation import generate_local_reply
    import json

    prompt = (
        f"Papel: {role}\nTarefa: {task}\n"
        f"Contexto: {json.dumps(context, ensure_ascii=False, default=str)}"
    )
    return generate_local_reply(prompt) or ""
