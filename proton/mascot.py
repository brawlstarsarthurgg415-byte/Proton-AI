"""Small original terminal mascot with task-specific animation frames."""
from __future__ import annotations

import itertools
import sys
import time

FRAMES = {
    "idle": ["  /\\_/\\\n ( o.o )\n  > ^ <", "  /\\_/\\\n ( -.- )\n  > ^ <"],
    "research": ["  /\\_/\\\n ( o.o )📖\n  >📚<", "  /\\_/\\\n ( ^.^ )📖\n  >📚<"],
    "download": ["  /\\_/\\\n ( o.o )\n  /⬇\\ ", "  /\\_/\\\n ( ^.^ )\n  /⬇\\ "],
    "code": ["  /\\_/\\\n ( •.• )\n  /⌨\\ ", "  /\\_/\\\n ( •̀.•́ )\n  /⌨\\ "],
    "test": ["  /\\_/\\\n ( o_o )✓\n  /🧪\\ ", "  /\\_/\\\n ( ^_^ )✓\n  /🧪\\ "],
    "review": ["  /\\_/\\\n (¬_¬ )\n  /📋\\ ", "  /\\_/\\\n ( o_o )\n  /📋\\ "],
    "plan": ["  /\\_/\\\n ( •.• )💭\n  /✎\\ ", "  /\\_/\\\n ( •.• )✨\n  /✎\\ "],
}

class ProtonMascot:
    """Render a compact, original mascot; animation is opt-in for TTYs."""
    def __init__(self, stream=None):
        self.stream = stream or sys.stdout
        self.state = "idle"

    def set_state(self, state: str) -> None:
        self.state = state if state in FRAMES else "idle"
        self.render(0)

    def render(self, frame: int = 0) -> None:
        if not getattr(self.stream, "isatty", lambda: False)():
            return
        art = FRAMES[self.state][frame % len(FRAMES[self.state])]
        self.stream.write("\033[s\033[H\033[2K" + art + "\n\033[u")
        self.stream.flush()

    def animate_once(self, delay: float = 0.22) -> None:
        if not getattr(self.stream, "isatty", lambda: False)():
            return
        for frame in itertools.cycle(FRAMES[self.state]):
            self.render(FRAMES[self.state].index(frame))
            time.sleep(delay)
            break
