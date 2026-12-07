"""Original small Proton cat mascot with task-specific expressions."""
from __future__ import annotations

FRAMES = {
    "idle": [" /\\_/\\ ", "( o.o ) ", " > ^ <  "],
    "research": [" /\\_/\\ ", "( o.o ) ", " >📖<   "],
    "download": [" /\\_/\\ ", "( o.o ) ", " >⬇<   "],
    "code": [" /\\_/\\ ", "( •.• ) ", " >⌨<   "],
    "test": [" /\\_/\\ ", "( o_o ) ", " >✓<   "],
    "review": [" /\\_/\\ ", "( -.- ) ", " >📋<   "],
    "plan": [" /\\_/\\ ", "( o.o ) ", " >✎<   "],
}


class ProtonMascot:
    """Compact cat mascot rendered inside the welcome panel."""
    def __init__(self, stream=None):
        self.state = "idle"

    def set_state(self, state: str) -> None:
        self.state = state if state in FRAMES else "idle"

    def art_lines(self) -> list[str]:
        return FRAMES[self.state]

    def render(self) -> None:
        return None

    def close(self) -> None:
        return None
