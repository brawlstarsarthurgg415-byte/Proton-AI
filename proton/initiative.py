"""Bounded proactive conversation prompts while the interactive terminal is open."""
from __future__ import annotations

import time


class InitiativeScheduler:
    """Speak occasionally during idle time; never execute tools or mutate files."""

    def __init__(self, first_delay: float = 60.0, repeat_delay: float = 300.0,
                 clock=time.monotonic) -> None:
        self.first_delay = max(10.0, float(first_delay))
        self.repeat_delay = max(60.0, float(repeat_delay))
        self._clock = clock
        self._last_activity = clock()
        self._last_spoke = self._last_activity
        self._count = 0
        self.enabled = True

    def activity(self) -> None:
        self._last_activity = self._clock()

    def poll(self) -> str | None:
        if not self.enabled:
            return None
        now = self._clock()
        delay = self.first_delay if self._count == 0 else self.repeat_delay
        if now - self._last_activity < delay or now - self._last_spoke < delay:
            return None
        self._last_spoke = now
        self._count += 1
        ideas = (
            "E aí, quer fazer o quê agora? Posso ajudar a começar um projeto ou explorar uma ideia.",
            "Tive uma ideia: podemos escolher uma tarefa pequena e construir um primeiro protótipo. O que acha?",
            "Enquanto estamos aqui, posso revisar a estrutura do projeto e sugerir melhorias. Quer que eu faça isso?",
            "Bora aprender ou criar alguma coisa? Posso propor um desafio seguro e cuidar do planejamento.",
        )
        return ideas[(self._count - 1) % len(ideas)]
