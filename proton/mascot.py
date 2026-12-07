"""Original Proton pixel mascot, drawn inside the welcome panel."""
from __future__ import annotations

FRAMES = {
    "idle": [
        "      .----.      ",
        "     / .--. \\     ",
        "    | |o  o| |    ",
        "    | | -- | |    ",
        "     \\ '--' /     ",
        "      '----'      ",
        "       /||\\       ",
        "      /_||_\\      ",
    ],
    "research": [
        "      .----.      ",
        "     / .--. \\     ",
        "    | |o  o| |  ? ",
        "    | | -- | |    ",
        "     \\ '--' /     ",
        "      '----'      ",
        "       /||\\       ",
        "      /_||_\\      ",
    ],
    "download": [
        "      .----.      ",
        "     / .--. \\     ",
        "    | |o  o| |    ",
        "    | | -- | |    ",
        "     \\ '--' /     ",
        "      '----'      ",
        "       /||\\       ",
        "       \\/         ",
    ],
    "code": [
        "      .----.      ",
        "     / .--. \\     ",
        "    | |^  ^| |    ",
        "    | | -- | |    ",
        "     \\ '--' /     ",
        "      '----'      ",
        "      _/||\\_      ",
        "     /_ || _\\     ",
    ],
    "test": [
        "      .----.      ",
        "     / .--. \\     ",
        "    | |o  o| |  ✓ ",
        "    | | -- | |    ",
        "     \\ '--' /     ",
        "      '----'      ",
        "       /||\\       ",
        "      /_||_\\      ",
    ],
    "review": [
        "      .----.      ",
        "     / .--. \\     ",
        "    | |¬  ¬| |    ",
        "    | | -- | |    ",
        "     \\ '--' /     ",
        "      '----'      ",
        "       /||\\       ",
        "      /_||_\\      ",
    ],
    "plan": [
        "      .----.      ",
        "     / .--. \\     ",
        "    | |o  o| |  * ",
        "    | | -- | |    ",
        "     \\ '--' /     ",
        "      '----'      ",
        "       /||\\       ",
        "      /_||_\\      ",
    ],
}


class ProtonMascot:
    """Mascot is rendered as ordinary terminal text inside the welcome panel."""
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
