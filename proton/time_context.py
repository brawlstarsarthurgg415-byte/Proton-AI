"""Real-time local clock and persistent absence tracking for Proton."""
from __future__ import annotations
import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

STATE_PATH = Path(os.environ.get("PROTON_CONFIG_DIR", str(Path.home() / ".config" / "proton"))) / "time_state.json"
_WEEKDAYS = ("segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo")
_MONTHS = ("janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro")

def current_time_context(now: datetime | None = None) -> dict[str, str]:
    current = now or datetime.now().astimezone()
    if current.tzinfo is None:
        current = current.astimezone()
    return {
        "iso": current.isoformat(timespec="seconds"),
        "date": f"{current.day} de {_MONTHS[current.month - 1]} de {current.year}",
        "weekday": _WEEKDAYS[current.weekday()],
        "time": current.strftime("%H:%M:%S"),
        "timezone": current.tzname() or "fuso local",
        "utc_offset": current.strftime("%z"),
    }

class TimeAwareSession:
    """Persist last-seen time and a stated short absence across restarts."""
    def __init__(self, path: str | Path = STATE_PATH) -> None:
        self.path = Path(path)

    def _read(self) -> dict[str, Any]:
        try:
            value = json.loads(self.path.read_text(encoding="utf-8"))
            return value if isinstance(value, dict) else {}
        except (OSError, ValueError, TypeError):
            return {}

    def _write(self, value: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temp = self.path.with_suffix(".tmp")
        temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")
        try:
            temp.chmod(0o600)
        except OSError:
            pass
        temp.replace(self.path)

    @staticmethod
    def _departure(message: str) -> str | None:
        clean = " ".join(message.strip().split())
        patterns = (
            r"^(?:vou ali|já volto|ja volto|volto já|volto ja|peraí|perai|um instante|rapidinho).*$",
            r"^(?:vou|preciso ir) (?:tomar|beber|buscar|pegar|fazer|resolver|ao|pra|para).*$",
        )
        if any(re.search(pattern, clean, re.IGNORECASE) for pattern in patterns):
            return clean[:180]
        return None

    def observe(self, message: str, now: datetime | None = None) -> dict[str, Any]:
        current = now or datetime.now().astimezone()
        if current.tzinfo is None:
            current = current.astimezone()
        state = self._read()
        previous = state.get("last_seen")
        elapsed_seconds = None
        if isinstance(previous, str):
            try:
                elapsed_seconds = max(0.0, (current - datetime.fromisoformat(previous)).total_seconds())
            except (ValueError, TypeError):
                pass
        pending = state.get("pending_activity")
        notice = ""
        if pending and elapsed_seconds is not None and elapsed_seconds >= 900:
            minutes = int(elapsed_seconds // 60)
            if minutes < 60:
                duration = f"{minutes} minutos"
            else:
                hours, remainder = divmod(minutes, 60)
                duration = f"{hours} hora" + ("" if hours == 1 else "s")
                if remainder:
                    duration += f" e {remainder} minutos"
            notice = f"O usuário voltou depois de {duration}. Antes, ele disse: {pending!r}. Comente isso naturalmente, sem fingir que viu o que ele fez."
            state["pending_activity"] = None
        departure = self._departure(message)
        if departure:
            state["pending_activity"] = departure
        state["last_seen"] = current.isoformat(timespec="seconds")
        self._write(state)
        return {"clock": current_time_context(current), "elapsed_seconds": elapsed_seconds, "return_notice": notice, "pending_activity": pending if notice else state.get("pending_activity")}
