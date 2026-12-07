"""First-run, opt-in setup for the optional 9Router Proxy."""
from __future__ import annotations

import getpass
import json
import os
from pathlib import Path

CONFIG_PATH = Path(os.environ.get(
    "PROTON_CONFIG_DIR", str(Path.home() / ".config" / "proton")
)) / "providers.json"
DEFAULT_BASE_URL = "http://127.0.0.1:20128/v1"


def load_provider_config() -> dict:
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        provider = data.get("ninerouter", {})
        return provider if isinstance(provider, dict) else {}
    except (OSError, ValueError, TypeError):
        return {}


def save_provider_config(base_url: str, model: str, api_key: str) -> None:
    if not base_url.startswith(("http://", "https://")):
        raise ValueError("O endereço precisa começar com http:// ou https://.")
    if not api_key.strip():
        raise ValueError("A chave da API não pode ficar vazia.")
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        payload = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        payload = {}
    if not isinstance(payload, dict):
        payload = {}
    payload["ninerouter"] = {
        "enabled": True,
        "base_url": base_url.rstrip("/"),
        "model": model.strip() or "auto",
        "api_key": api_key.strip(),
    }
    temporary = CONFIG_PATH.with_suffix(".tmp")
    temporary.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    try:
        temporary.chmod(0o600)
    except OSError:
        pass
    temporary.replace(CONFIG_PATH)
    try:
        CONFIG_PATH.chmod(0o600)
    except OSError:
        pass


def save_local_preference() -> None:
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    data["ninerouter"] = {"enabled": False}
    CONFIG_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        CONFIG_PATH.chmod(0o600)
    except OSError:
        pass


def disable_provider() -> None:
    if CONFIG_PATH.exists():
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        data["ninerouter"] = {"enabled": False}
        CONFIG_PATH.write_text(json.dumps(data, indent=2), encoding="utf-8")
        try:
            CONFIG_PATH.chmod(0o600)
        except OSError:
            pass


def configured_worker():
    provider = load_provider_config()
    if not provider.get("enabled") or not provider.get("api_key"):
        return None
    from .providers.ninerouter import NineRouterConfig, NineRouterWorker
    return NineRouterWorker(NineRouterConfig(
        base_url=str(provider.get("base_url", DEFAULT_BASE_URL)),
        api_key=str(provider["api_key"]),
        model=str(provider.get("model", "auto")),
    ))


def first_run_setup(force: bool = False) -> None:
    if load_provider_config() and not force:
        return
    print("\nPROTON — CONFIGURAÇÃO INICIAL")
    print("Deseja habilitar agentes online pelo 9Router Proxy?")
    print("  1. Sim, configurar agora")
    print("  2. Não, usar somente o modo local")
    print("  3. Perguntar depois")
    choice = input("Escolha [2]: ").strip()
    if choice != "1":
        save_local_preference()
        print("Modo local mantido. Você pode configurar depois com /online setup.")
        return
    base_url = input(f"Endereço do 9Router [{DEFAULT_BASE_URL}]: ").strip() or DEFAULT_BASE_URL
    model = input("Modelo do 9Router [auto]: ").strip() or "auto"
    api_key = getpass.getpass("Chave da API (não será exibida): ").strip()
    if not api_key:
        save_local_preference()
        print("Nenhuma chave informada; o Proton continuará no modo local.")
        return
    try:
        save_provider_config(base_url, model, api_key)
    except ValueError as exc:
        save_local_preference()
        print(f"Configuração não salva: {exc}. O modo local foi mantido.")
        return
    print("Configuração salva em arquivo local com permissão 0600. Use /online test para testar a conexão.")


def save_agent_model(role: str, model: str) -> None:
    """Persist one specialist model override without changing provider credentials."""
    from .agent_models import AGENT_PROFILES, validate_model_id
    if role not in AGENT_PROFILES:
        raise ValueError("Agente desconhecido. Consulte /agents.")
    selected = validate_model_id(model)
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    models = data.setdefault("agent_models", {})
    if not isinstance(models, dict):
        models = {}
        data["agent_models"] = models
    if selected == "auto":
        models.pop(role, None)
    else:
        models[role] = selected
    CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
    temporary = CONFIG_PATH.with_suffix(".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        temporary.chmod(0o600)
    except OSError:
        pass
    temporary.replace(CONFIG_PATH)
    try:
        CONFIG_PATH.chmod(0o600)
    except OSError:
        pass


def configured_agent_worker():
    """Build a role-aware router; all credentials remain in the private config file."""
    provider = load_provider_config()
    if not provider.get("enabled") or not provider.get("api_key"):
        return None
    from .agent_models import AgentModelRouter
    try:
        data = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        data = {}
    agent_models = data.get("agent_models", {}) if isinstance(data, dict) else {}
    return AgentModelRouter(provider, agent_models if isinstance(agent_models, dict) else {})
