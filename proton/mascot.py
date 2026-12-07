"""Small original animated mascot for the Proton terminal."""
from __future__ import annotations

FRAMES = {
    "idle": [" /\\_/\\ ", "( o.o ) ", " > ^ <  "],
    "research": [" /\\_/\\ ", "( o.o )📖", " >📚<   "],
    "download": [" /\\_/\\ ", "( o.o ) ", " /⬇\\   "],
    "code": [" /\\_/\\ ", "( •.• ) ", " /⌨\\   "],
    "test": [" /\\_/\\ ", "( o_o )✓", " /🧪\\   "],
    "review": [" /\\_/\\ ", "(¬_¬ ) ", " /📋\\   "],
    "plan": [" /\\_/\\ ", "( •.• )💭", " /✎\\   "],
}


class ProtonMascot:
    """Mascot art is rendered inside the fixed Proton header, never over terminal text."""
    def __init__(self, stream=None):
        self.state = "idle"

    def set_state(self, state: str) -> None:
        self.state = state if state in FRAMES else "idle"

    def art_lines(self) -> list[str]:
        return FRAMES[self.state]

    def render(self) -> None:
        # Kept as a no-op for compatibility: drawing at absolute cursor coordinates
        # caused the mascot to escape the HUD and overwrite scrolling terminal output.
        return None

    def close(self) -> None:
        return None
