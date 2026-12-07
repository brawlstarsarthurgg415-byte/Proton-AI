"""Curated offline reference library from permissively licensed AI projects."""
from __future__ import annotations

import json
import re
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "knowledge" / "open_source_catalog.json"
LIBRARY = Path.home() / ".local" / "share" / "proton" / "knowledge" / "open-source"
MAX_SOURCE_BYTES = 180_000
ALLOWED_LICENSES = {"Apache-2.0", "MIT", "BSD-3-Clause"}


class OpenKnowledgeError(RuntimeError):
    pass


def _catalog() -> list[dict[str, Any]]:
    data = json.loads(CATALOG.read_text(encoding="utf-8"))
    return list(data.get("sources", []))


def _download(url: str, timeout: int = 20) -> str:
    request = urllib.request.Request(url, headers={"User-Agent": "Proton-AI-Knowledge/1.0"})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read(MAX_SOURCE_BYTES + 1)
    except (urllib.error.URLError, TimeoutError) as exc:
        raise OpenKnowledgeError(f"Falha ao consultar {url}: {exc}") from exc
    if len(raw) > MAX_SOURCE_BYTES:
        raise OpenKnowledgeError(f"Arquivo excedeu o limite de {MAX_SOURCE_BYTES} bytes: {url}")
    return raw.decode("utf-8", errors="replace")


def sync() -> dict[str, Any]:
    """Fetch only README/LICENSE from the allowlisted repositories and verify license text."""
    LIBRARY.mkdir(parents=True, exist_ok=True)
    result = {"downloaded": [], "skipped": [], "errors": []}
    for source in _catalog():
        source_id = str(source["id"])
        repository = str(source["repository"])
        branch = str(source["branch"])
        expected_license = str(source["license"])
        if expected_license not in ALLOWED_LICENSES:
            result["skipped"].append(f"{source_id}: licença fora da lista permitida")
            continue
        base = f"https://raw.githubusercontent.com/{repository}/{branch}"
        try:
            license_text = _download(base + "/LICENSE")
            license_ok = (
                ("Apache License" in license_text and expected_license == "Apache-2.0")
                or ("MIT License" in license_text and expected_license == "MIT")
                or ("BSD 3-Clause" in license_text and expected_license == "BSD-3-Clause")
            )
            if not license_ok:
                result["skipped"].append(f"{source_id}: licença não corresponde ao catálogo")
                continue
            readme = _download(base + "/README.md")
            if not readme.strip():
                result["skipped"].append(f"{source_id}: README vazio")
                continue
            folder = LIBRARY / source_id
            folder.mkdir(parents=True, exist_ok=True)
            (folder / "README.md").write_text(readme, encoding="utf-8")
            metadata = {
                "id": source_id,
                "name": source.get("name", source_id),
                "repository": repository,
                "url": f"https://github.com/{repository}",
                "license": expected_license,
                "topics": source.get("topics", []),
            }
            (folder / "source.json").write_text(
                json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            result["downloaded"].append(source_id)
        except (OpenKnowledgeError, OSError, KeyError, ValueError) as exc:
            result["errors"].append(f"{source_id}: {exc}")
    return result


def status() -> dict[str, Any]:
    sources = []
    if LIBRARY.is_dir():
        for metadata_path in sorted(LIBRARY.glob("*/source.json")):
            try:
                metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
                readme = metadata_path.with_name("README.md")
                metadata["bytes"] = readme.stat().st_size if readme.is_file() else 0
                sources.append(metadata)
            except (OSError, ValueError):
                continue
    return {"count": len(sources), "sources": sources, "path": str(LIBRARY)}


def search(query: str, limit: int = 5) -> list[dict[str, Any]]:
    tokens = set(re.findall(r"[\wÀ-ÿ]+", query.casefold()))
    if not tokens or not LIBRARY.is_dir():
        return []
    ranked: list[tuple[int, dict[str, Any]]] = []
    for path in LIBRARY.glob("*/README.md"):
        try:
            text = path.read_text(encoding="utf-8", errors="replace")
            metadata = json.loads(path.with_name("source.json").read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        words = Counter(re.findall(r"[\wÀ-ÿ]+", text.casefold()))
        score = sum(min(3, words[token]) for token in tokens)
        if score <= 0:
            continue
        lines = text.splitlines()
        matching = []
        for index, line in enumerate(lines):
            line_tokens = set(re.findall(r"[\wÀ-ÿ]+", line.casefold()))
            if tokens & line_tokens:
                excerpt = " ".join(lines[max(0, index - 1):min(len(lines), index + 2)])
                matching.append(excerpt[:900])
                if len(matching) == 2:
                    break
        ranked.append((score, {
            "source": metadata.get("name", path.parent.name),
            "url": metadata.get("url", ""),
            "license": metadata.get("license", "unknown"),
            "excerpt": "\n".join(matching),
        }))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [item for _, item in ranked[:max(1, limit)]]


def format_results(results: list[dict[str, Any]]) -> str:
    if not results:
        return "Nenhuma referência open source relevante foi encontrada na biblioteca local."
    return "\n\n".join(
        f"[{item['source']} | {item['license']}] {item['url']}\n{item['excerpt']}"
        for item in results
    )
