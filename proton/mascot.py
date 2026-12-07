"""Small original animated mascot for the Proton terminal."""
from __future__ import annotations

import shutil
import sys
import threading

FRAMES = {
    "idle": [
        [" /\\_/\\  ", "( o.o ) ", " > ^ <  "],
        [" /\\_/\\  ", "( -.- ) ", " > ^ <  "],
    ],
    "research": [
        [" /\\_/\\  ", "( o.o )📖", " >📚<   "],
        [" /\\_/\\  ", "( ^.^ )📖", " >📚<   "],
    ],
    "download": [
        [" /\\_/\\  ", "( o.o ) ", " /⬇\\   "],
        [" /\\_/\\  ", "( ^.^ ) ", " /⬇\\   "],
    ],
    "code": [
        [" /\\_/\\  ", "( •.• ) ", " /⌨\\   "],
        [" /\\_/\\  ", "( •̀.•́ )", " /⌨\\   "],
    ],
    "test": [
        [" /\\_/\\  ", "( o_o )✓", " /🧪\\   "],
        [" /\\_/\\  ", "( ^_^ )✓", " /🧪\\   "],
    ],
    "review": [
        [" /\\_/\\  ", "(¬_¬ ) ", " /📋\\   "],
        [" /\\_/\\  ", "( o_o ) ", " /📋\\   "],
    ],
    "plan": [
        [" /\\_/\\  ", "( •.• )💭", " /✎\\   "],
        [" /\\_/\\  ", "( •.• )✨", " /✎\\   "],
    ],
}

class ProtonMascot:
    """A tiny original bookish creature animated in the terminal's top-right."""
    def __init__(self, stream=None):
        self.stream = stream or sys.stdout
        self.state = "idle"
        self._stop = threading.Event()
        self._thread = None
        self._frame = 0
        self._lock = threading.Lock()

    def set_state(self, state: str) -> None:
        with self._lock:
            self.state = state if state in FRAMES else "idle"
            self._frame = 0
        self.render()
        if getattr(self.stream, "isatty", lambda: False)() and (self._thread is None or not self._thread.is_alive()):
            self._stop.clear()
            self._thread = threading.Thread(target=self._animate, name="proton-mascot", daemon=True)
            self._thread.start()

    def render(self) -> None:
        if not getattr(self.stream, "isatty", lambda: False)():
            return
        width = shutil.get_terminal_size((80, 24)).columns
        if width < 72:
            return
        with self._lock:
            frames = FRAMES[self.state]
            art = frames[self._frame % len(frames)]
            self._frame = (self._frame + 1) % len(frames)
        col = max(62, width - 11)
        self.stream.write("\\033[s")
        for row, line in enumerate(art, 1):
            self.stream.write(f"\\033[{row};{col}H\\033[2K{line}")
        self.stream.write("\\033[u")
        self.stream.flush()

    def _animate(self) -> None:
        while not self._stop.wait(0.28):
            self.render()

    def close(self) -> None:
        self._stop.set()
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=0.5)
