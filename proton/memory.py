"""Private local memory with optional per-agent stores."""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PRIVATE_HOME = Path.home() / ".local" / "share" / "proton"
DEFAULT_PATH = PRIVATE_HOME / "memory" / "private.json"
AGENT_MEMORY_DIR = PRIVATE_HOME / "memory" / "agents"
LEGACY_PATH = Path("data/knowledge.json")


def agent_memory_path(agent_id: str) -> Path:
    """Return a sanitized private memory path for one agent."""
    safe = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(agent_id)).strip("-")
    if not safe:
        raise ValueError("Identificador de agente inválido.")
    return AGENT_MEMORY_DIR / f"{safe}.json"


class Memory:
    def __init__(self, path: str | Path | None = None) -> None:
        self._uses_default = path is None
        self.path = Path(path).expanduser() if path is not None else DEFAULT_PATH
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists():
            self._migrate_legacy_if_needed()
            if not self.path.exists():
                self._write([])

    def _migrate_legacy_if_needed(self) -> None:
        if not self._uses_default or not LEGACY_PATH.is_file():
            return
        try:
            data = json.loads(LEGACY_PATH.read_text(encoding="utf-8"))
            if isinstance(data, list):
                self._write(data)
        except (OSError, ValueError):
            return

    def _read(self) -> list[dict[str, Any]]:
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return []
        return data if isinstance(data, list) else []

    def _write(self, items: list[dict[str, Any]]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        temporary = self.path.with_suffix(self.path.suffix + ".tmp")
        temporary.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
        temporary.replace(self.path)

    def add(self, text: str, source: str = "user", *, max_items: int | None = None) -> dict[str, Any]:
        clean = " ".join(text.split())
        if not clean:
            raise ValueError("O conhecimento não pode estar vazio.")
        items = self._read()
        item = {
            "id": (max((int(row.get("id", 0)) for row in items), default=0) + 1),
            "text": clean,
            "source": source,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        items.append(item)
        if max_items is not None:
            items = items[-max(1, int(max_items)):]
        self._write(items)
        return item

    def all(self) -> list[dict[str, Any]]:
        return self._read()

    def search(self, query: str, limit: int = 8) -> list[dict[str, Any]]:
        """Retrieve relevant private lessons with their source and date intact."""
        tokens = Counter(re.findall(r"[\wÀ-ÿ]+", query.casefold()))
        if not tokens:
            return []
        ranked: list[tuple[int, dict[str, Any]]] = []
        for item in self._read():
            content = str(item.get("text", ""))
            words = Counter(re.findall(r"[\wÀ-ÿ]+", content.casefold()))
            score = sum(min(count, words[word]) for word, count in tokens.items())
            if score:
                ranked.append((score, item))
        ranked.sort(key=lambda pair: (pair[0], str(pair[1].get("created_at", ""))), reverse=True)
        return [item for _, item in ranked[:max(1, limit)]]
