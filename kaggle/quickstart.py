"""Run this file from a Kaggle notebook after cloning the repository."""
from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

REPOSITORY = "https://github.com/brawlstarsarthurgg415-byte/Proton-AI.git"
BRANCH = "Proton-IA-Kaggle-V1-beta"
WORKDIR = Path("/kaggle/working/Proton-AI")

if not WORKDIR.exists():
    subprocess.run(
        ["git", "clone", "--depth", "1", "--branch", BRANCH, REPOSITORY, str(WORKDIR)],
        check=True,
    )
else:
    subprocess.run(["git", "-C", str(WORKDIR), "fetch", "origin", BRANCH], check=True)
    subprocess.run(
        ["git", "-C", str(WORKDIR), "checkout", "-B", BRANCH, "FETCH_HEAD"],
        check=True,
    )

requirements = WORKDIR / "kaggle" / "requirements.txt"
subprocess.run(
    [sys.executable, "-m", "pip", "install", "-q", "-r", str(requirements)],
    check=True,
)

sys.path.insert(0, str(WORKDIR / "kaggle"))

from proton_kaggle import ProtonRuntime, ProtonTeam  # noqa: E402

model_id = os.environ.get("PROTON_MODEL_ID", "Qwen/Qwen3-4B-Instruct-2507")
runtime = ProtonRuntime.load(model_id=model_id, max_gpus=2)
team = ProtonTeam(runtime)

print("\n=== PROTON IA BETA | ONLINE ===")
print(team.status())

# First smoke test uses Low to verify the whole multi-agent pipeline cheaply.
result = team.run(
    "Explique como organizar um pequeno projeto de jogo 2D em etapas.",
    effort="Low",
)
print("\n=== RESULTADO DO TESTE ===")
print(result["final_answer"])
