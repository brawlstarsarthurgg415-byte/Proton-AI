"""One-command Kaggle installer/launcher for Proton IA Beta."""
from __future__ import annotations
import argparse, os, secrets, subprocess, sys
from pathlib import Path

REPO = "https://github.com/brawlstarsarthurgg415-byte/Proton-AI.git"
BRANCH = "Proton-IA-Kaggle-V1-beta"
ROOT = Path("/kaggle/working/Proton-AI")
DATA = Path("/kaggle/working/proton-data")

def run(cmd):
    print("+", " ".join(map(str, cmd)), flush=True)
    subprocess.run(cmd, check=True)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="Qwen/Qwen3-4B-Instruct-2507")
    parser.add_argument("--port", type=int, default=7860)
    parser.add_argument("--max-gpus", type=int, default=2)
    parser.add_argument("--skip-install", action="store_true")
    args, _unknown = parser.parse_known_args()

    if not Path("/kaggle/working").exists():
        raise SystemExit("Este instalador foi feito para executar dentro do Kaggle.")
    if not ROOT.exists():
        run(["git", "clone", "--depth", "1", "--branch", BRANCH, REPO, str(ROOT)])
    else:
        run(["git", "-C", str(ROOT), "fetch", "--depth", "1", "origin", BRANCH])
        run(["git", "-C", str(ROOT), "checkout", "-B", BRANCH, "FETCH_HEAD"])

    req = ROOT / "kaggle" / "requirements.txt"
    if not args.skip_install:
        run([sys.executable, "-m", "pip", "install", "-q", "-r", str(req)])

    import torch
    print("\n=== Diagnóstico ===")
    print("Python:", sys.version.split()[0])
    print("PyTorch:", torch.__version__)
    print("CUDA:", torch.cuda.is_available())
    if not torch.cuda.is_available():
        raise SystemExit("GPU/CUDA não encontrada. Ative GPU nas opções do Kaggle.")
    for i in range(torch.cuda.device_count()):
        print(f"GPU {i}: {torch.cuda.get_device_name(i)}")

    sys.path.insert(0, str(ROOT / "kaggle"))
    from proton_kaggle import ProtonRuntime, ProtonTeam
    from proton_api import serve

    DATA.mkdir(parents=True, exist_ok=True)
    key_path = DATA / "api_key.txt"
    key = os.environ.get("PROTON_API_KEY")
    if not key and key_path.exists():
        key = key_path.read_text(encoding="utf-8").strip()
    if not key:
        key = "proton_" + secrets.token_urlsafe(36)
    os.environ["PROTON_API_KEY"] = key
    key_path.write_text(key + "\n", encoding="utf-8")
    try:
        key_path.chmod(0o600)
    except OSError:
        pass

    print("\n=== Carregando modelo ===")
    runtime = ProtonRuntime.load(model_id=args.model, max_gpus=args.max_gpus)
    team = ProtonTeam(runtime, data_dir=str(DATA))
    status = team.status()
    print("\n=== Teste dos componentes ===")
    assert status["agents"] and status["devices"]
    print("OK: modelo carregado")
    print("OK: agentes registrados:", len(status["agents"]))
    print("OK: GPUs utilizadas:", status["devices"])
    print("OK: histórico:", status["history_file"])
    print("\\n=== Teste rápido de inferência ===")
    smoke = team.run("Responda apenas: PROTON TESTE OK", effort="Low")
    if not smoke.get("final_answer"):
        raise RuntimeError("O teste de inferência não produziu resposta.")
    print("OK: planejamento, especialista, QA e diretor responderam.")
    print("\\n=== Teste local da API ===")
    import proton_api, threading, urllib.request
    from http.server import ThreadingHTTPServer
    proton_api.TEAM = team
    proton_api.API_KEY = key
    test_server = ThreadingHTTPServer(("127.0.0.1", 0), proton_api.Handler)
    test_thread = threading.Thread(target=test_server.serve_forever, daemon=True)
    test_thread.start()
    test_port = test_server.server_address[1]
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{test_port}/health", timeout=5) as response:
            assert response.status == 200
        request = urllib.request.Request(
            f"http://127.0.0.1:{test_port}/v1/status",
            headers={"Authorization": "Bearer " + key})
        with urllib.request.urlopen(request, timeout=5) as response:
            assert response.status == 200
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{test_port}/v1/status", timeout=5)
            raise AssertionError("A API aceitou uma requisição sem chave.")
        except urllib.error.HTTPError as exc:
            assert exc.code == 401
        print("OK: health, autenticação válida e bloqueio sem chave.")
    finally:
        test_server.shutdown()
        test_server.server_close()
    print("\\n=== Credencial da API ===")
    print("API KEY (guarde em local privado; não publique):")
    print(key)
    print("A chave também está em:", key_path)
    print("\nA API ficará acessível dentro da sessão Kaggle em localhost.")
    print("Para conectar o Termux pela internet será necessário configurar o relay seguro.")
    serve(team, host="127.0.0.1", port=args.port)

if __name__ == "__main__":
    main()
