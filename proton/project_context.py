"""Project onboarding and local diagnostics for the Proton coding agent."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

from .agent_tools import Workspace

PROJECT_MARKERS = {
    "pyproject.toml": "Python",
    "package.json": "Node.js",
    "Cargo.toml": "Rust",
    "go.mod": "Go",
    "pom.xml": "Java/Maven",
    "build.gradle": "Java/Gradle",
    "composer.json": "PHP",
    "Gemfile": "Ruby",
    "Package.swift": "Swift",
    "CMakeLists.txt": "C/C++ (CMake)",
    "pubspec.yaml": "Dart/Flutter",
}


def _project_files(workspace: Workspace, limit: int = 80) -> list[str]:
    found: list[str] = []
    for base, dirs, files in __import__("os").walk(workspace.root):
        dirs[:] = sorted(
            d for d in dirs
            if d not in {".git", ".venv", "venv", "__pycache__", "node_modules", "target", ".proton-backups"}
            and not d.startswith(".")
        )
        relative = Path(base).relative_to(workspace.root)
        for name in sorted(files):
            if name.startswith(".") and name not in {".gitignore", ".python-version"}:
                continue
            if name in {".env", ".env.local", ".env.production", "credentials.json", "secrets.json"}:
                continue
            path = (Path(base) / name)
            if path.suffix.casefold() in {".pem", ".key", ".p12", ".pfx", ".jks", ".keystore"}:
                continue
            found.append(str((relative / name)) if str(relative) != "." else name)
            if len(found) >= limit:
                return found
    return found


def render_project_instructions(workspace: Workspace) -> str:
    """Create a conservative, editable project guide without executing project code."""
    root_files = {p.name for p in workspace.root.iterdir() if p.is_file()}
    stacks = [label for marker, label in PROJECT_MARKERS.items() if marker in root_files]
    files = _project_files(workspace)
    readme = ""
    for name in ("README.md", "README", "readme.md"):
        if name in root_files:
            try:
                readme = workspace.read_file(name)[:6000].strip()
            except (OSError, ValueError):
                pass
            break
    package_scripts: list[str] = []
    package_path = workspace.root / "package.json"
    if package_path.is_file() and package_path.stat().st_size <= 100_000:
        try:
            package = json.loads(package_path.read_text(encoding="utf-8"))
            scripts = package.get("scripts", {})
            if isinstance(scripts, dict):
                package_scripts = [f"- `npm run {key}`" for key in sorted(scripts)[:20]]
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            package_scripts = []
    lines = [
        "# Instruções do projeto — Proton",
        "",
        "> Arquivo gerado por `/init`. Revise e personalize as seções marcadas.",
        "",
        "## Objetivo e arquitetura",
        "- [Preencha o objetivo principal deste projeto.]",
        "- [Descreva os módulos e como eles se relacionam.]",
        "",
        "## Tecnologias detectadas",
    ]
    lines.extend(f"- {stack}" for stack in stacks) if stacks else lines.append("- Não foi possível detectar um manifesto de tecnologia na raiz.")
    lines.extend(["", "## Estrutura observada"])
    lines.extend(f"- `{item}`" for item in files) if files else lines.append("- Nenhum arquivo de projeto encontrado.")
    lines.extend([
        "",
        "## Comandos de validação",
        "- [Adicione os comandos oficiais de teste, lint e build.]",
    ])
    lines.extend(package_scripts)
    lines.extend([
        "",
        "## Regras para o agente",
        "- Leia o código relacionado antes de propor alterações.",
        "- Preserve convenções e compatibilidade existentes.",
        "- Não leia nem exponha credenciais, tokens ou arquivos .env.",
        "- Antes de editar, explique o plano e mostre o diff proposto.",
        "- Peça autorização antes de gravar arquivos ou executar comandos.",
        "- Depois de alterar, execute testes relevantes autorizados e relate os resultados reais.",
        "- Não declare uma tarefa concluída sem evidências de verificação.",
        "",
        "## Resumo do README",
        readme if readme else "[Nenhum README encontrado. Adicione aqui o contexto do projeto.]",
        "",
    ])
    return "\n".join(lines)


def diagnose_workspace(workspace: Workspace) -> list[tuple[str, str]]:
    """Run local, read-only checks; never installs packages or executes project scripts."""
    results: list[tuple[str, str]] = []
    results.append(("Python", f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"))
    results.append(("Workspace", str(workspace.root) if workspace.root.is_dir() else "ERRO: pasta ausente"))
    detected = [label for marker, label in PROJECT_MARKERS.items() if (workspace.root / marker).is_file()]
    results.append(("Tecnologias", ", ".join(detected) if detected else "nenhum manifesto reconhecido"))
    results.append(("Git", "disponível" if shutil.which("git") else "não encontrado"))
    results.append(("Python", "interpretador disponível" if shutil.which("python") or shutil.which("python3") else "não encontrado"))
    tests = any((workspace.root / name).exists() for name in ("tests", "test", "spec"))
    results.append(("Testes", "pasta encontrada" if tests else "nenhuma pasta tests/test/spec na raiz"))
    try:
        workspace.resolve(".")
        results.append(("Limites de caminho", "proteção ativa"))
    except ValueError as exc:
        results.append(("Limites de caminho", f"ERRO: {exc}"))
    return results
