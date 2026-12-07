"""Safe, opt-in AFK project generation in Proton's private data directory."""
from __future__ import annotations

import argparse
import json
import os
import re
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

HOME = Path.home() / ".local" / "share" / "proton"
PROJECTS = HOME / "afk-projects"
PID_FILE = HOME / "afk-projects.pid"
LOG_FILE = HOME / "afk-projects.log"
ALLOWED_SUFFIXES = {".html", ".css", ".js", ".json", ".md", ".txt", ".svg"}
MAX_FILES = 5
MAX_FILE_BYTES = 10_000
MAX_PROJECT_BYTES = 30_000
MAX_PROJECTS_PER_DAY = 3
INTERVAL_SECONDS = 3600


class AfkProjectError(RuntimeError):
    pass


def _log(message: str) -> None:
    HOME.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat()
    with LOG_FILE.open("a", encoding="utf-8") as stream:
        stream.write(f"[{stamp}] {message[:500]}\n")


def _parse_payload(raw: str) -> dict[str, Any]:
    text = raw.strip()
    text = re.sub(r"^\x60{3}(?:json)?\s*|\s*\x60{3}$", "", text, flags=re.I)
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        raise AfkProjectError("O modelo não retornou JSON válido.") from exc
    if not isinstance(value, dict) or not isinstance(value.get("files"), list):
        raise AfkProjectError("A resposta precisa conter um objeto com a lista files.")
    return value


def _validate_files(items: list[Any]) -> list[tuple[str, str]]:
    if not 1 <= len(items) <= MAX_FILES:
        raise AfkProjectError(f"O projeto precisa ter entre 1 e {MAX_FILES} arquivos.")
    output: list[tuple[str, str]] = []
    total = 0
    seen: set[str] = set()
    for item in items:
        if not isinstance(item, dict):
            raise AfkProjectError("Formato de arquivo inválido.")
        name, content = item.get("name"), item.get("content")
        if not isinstance(name, str) or not isinstance(content, str):
            raise AfkProjectError("Cada arquivo precisa de name e content em texto.")
        path = Path(name)
        if path.name != name or name.startswith(".") or name in {"", ".", ".."}:
            raise AfkProjectError("Só são permitidos nomes simples de arquivo, sem pastas.")
        if path.suffix.lower() not in ALLOWED_SUFFIXES:
            raise AfkProjectError(f"Extensão não permitida: {path.suffix}")
        if name.casefold() in seen:
            raise AfkProjectError("O modelo repetiu o nome de um arquivo.")
        seen.add(name.casefold())
        size = len(content.encode("utf-8"))
        total += size
        if size > MAX_FILE_BYTES or total > MAX_PROJECT_BYTES:
            raise AfkProjectError("O projeto excedeu o limite de tamanho.")
        if path.suffix.lower() == ".js":
            blocked = re.search(
                r"\b(fetch|XMLHttpRequest|WebSocket|eval|Function|import|require)\b|"
                r"document\.cookie|localStorage|sessionStorage|indexedDB",
                content, re.I,
            )
            if blocked:
                raise AfkProjectError("JavaScript com rede, carregamento dinâmico ou armazenamento foi bloqueado.")
        if path.suffix.lower() == ".html":
            script_tags = re.findall(r"<script\b[^>]*>", content, re.I)
            for tag in script_tags:
                if not re.fullmatch(r"""<script\s+src\s*=\s*(['"])script\.js\1\s*>""", tag, re.I):
                    raise AfkProjectError("Scripts inline ou referências de script fora de script.js foram bloqueados.")
            if re.search(r"https?://|<iframe|<object|<embed", content, re.I):
                raise AfkProjectError("Recursos externos e conteúdo incorporado não são permitidos.")
        if path.suffix.lower() == ".css" and re.search(
            r"https?://|@import|url\s*\(", content, re.I,
        ):
            raise AfkProjectError("CSS com recursos externos foi bloqueado.")
        output.append((name, content))
    if "index.html" not in seen:
        raise AfkProjectError("O projeto web precisa incluir index.html.")
    return output


def generate_once() -> Path:
    from .online_setup import configured_worker
    worker = configured_worker()
    if worker is None:
        raise AfkProjectError("Configure o 9Router primeiro com /online setup.")
    task = (
        "Crie um mini-projeto web original, útil e divertido para abrir localmente no navegador. "
        "Responda SOMENTE JSON válido no formato {\"title\":\"...\","
        "\"files\":[{\"name\":\"index.html\",\"content\":\"...\"}]}. "
        "Inclua index.html e, se necessário, style.css, script.js e README.md. "
        "Máximo 5 arquivos e 10 KB por arquivo. Use apenas HTML/CSS/JS local; sem rede, "
        "sem bibliotecas externas, sem APIs externas, sem cookies, sem armazenamento persistente, "
        "sem eval, sem imports, sem comandos, sem instalação e sem coleta de dados. "
        "Não gere conteúdo perigoso, adulto ou que envolva riscos. Faça algo que funcione "
        "offline, com interface bem acabada e instruções curtas. Escape corretamente as strings JSON."
    )
    raw = worker("afk-project-builder", task, {
        "purpose": "Create one harmless offline mini-project for the user to inspect later.",
        "constraints": "Never execute the project. Files are written only into Proton's private afk-projects folder.",
    })
    payload = _parse_payload(raw)
    files = _validate_files(payload["files"])
    title = str(payload.get("title") or "projeto-proton").strip()
    slug = re.sub(r"[^a-z0-9]+", "-", title.casefold()).strip("-")[:32] or "projeto-proton"
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    target = PROJECTS / f"{stamp}-{slug}"
    target.mkdir(parents=True, exist_ok=False)
    for name, content in files:
        destination = target / name
        temporary = destination.with_suffix(destination.suffix + ".tmp")
        temporary.write_text(content, encoding="utf-8")
        temporary.replace(destination)
    (target / "PROTON-INFO.txt").write_text(
        "Projeto criado automaticamente pelo Proton.\n"
        "Revise os arquivos antes de abrir. O Proton não executou este projeto.\n",
        encoding="utf-8",
    )
    return target


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ProcessLookupError):
        return False


def status() -> str:
    if not PID_FILE.is_file():
        return "AFK desligado."
    try:
        pid = int(PID_FILE.read_text(encoding="utf-8").strip())
    except (OSError, ValueError):
        return "Arquivo de estado inválido; AFK não está confirmado como ativo."
    if _pid_alive(pid):
        return f"AFK ativo (PID {pid}). Pasta: {PROJECTS}"
    PID_FILE.unlink(missing_ok=True)
    return "AFK desligado (processo anterior não está ativo)."


def start() -> str:
    current = status()
    if current.startswith("AFK ativo"):
        return current
    HOME.mkdir(parents=True, exist_ok=True)
    command = [sys.executable, "-m", "proton.afk_projects", "daemon"]
    with LOG_FILE.open("a", encoding="utf-8") as log:
        process = subprocess.Popen(
            command, stdin=subprocess.DEVNULL, stdout=log, stderr=log,
            start_new_session=True, close_fds=True,
        )
    PID_FILE.write_text(str(process.pid), encoding="utf-8")
    return f"AFK iniciado (PID {process.pid}). Intervalo: 1 hora. Pasta: {PROJECTS}"


def stop() -> str:
    if not PID_FILE.is_file():
        return "AFK já está desligado."
    try:
        pid = int(PID_FILE.read_text(encoding="utf-8").strip())
        os.kill(pid, signal.SIGTERM)
    except (OSError, ValueError, ProcessLookupError):
        pass
    PID_FILE.unlink(missing_ok=True)
    return "Solicitação de parada enviada ao AFK."


def _daemon() -> None:
    HOME.mkdir(parents=True, exist_ok=True)
    PID_FILE.write_text(str(os.getpid()), encoding="utf-8")
    _log("AFK iniciado; geração limitada a três projetos por dia.")
    try:
        while True:
            today = datetime.now().date().isoformat()
            made_today = 0
            if PROJECTS.is_dir():
                made_today = sum(1 for p in PROJECTS.iterdir()
                                 if p.is_dir() and p.name.startswith(today.replace("-", "")))
            if made_today < MAX_PROJECTS_PER_DAY:
                try:
                    folder = generate_once()
                    _log(f"Projeto criado: {folder.name}")
                except Exception as exc:
                    _log(f"Geração não concluída: {type(exc).__name__}: {exc}")
            else:
                _log("Limite diário atingido; nenhuma geração executada.")
            time.sleep(INTERVAL_SECONDS)
    finally:
        PID_FILE.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(prog="proton-afk")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("start", help="iniciar geração automática em segundo plano")
    sub.add_parser("stop", help="parar geração automática")
    sub.add_parser("status", help="verificar o estado")
    sub.add_parser("once", help="criar um único projeto agora")
    sub.add_parser("daemon", help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        if args.command == "start":
            print(start())
        elif args.command == "stop":
            print(stop())
        elif args.command == "status":
            print(status())
        elif args.command == "once":
            print(f"Projeto criado: {generate_once()}")
        elif args.command == "daemon":
            _daemon()
    except (AfkProjectError, OSError, RuntimeError, ValueError) as exc:
        parser.exit(2, f"Erro: {exc}\n")


if __name__ == "__main__":
    main()
