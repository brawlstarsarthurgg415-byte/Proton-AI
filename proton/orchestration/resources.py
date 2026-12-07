"""Logical CPU/RAM/GPU budgeting; this does not physically partition hardware."""
from __future__ import annotations

import os
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class SystemResources:
    cpu_cores: int
    ram_mb: int
    gpu_available: bool = False
    gpu_memory_mb: int = 0

    @classmethod
    def detect(cls) -> "SystemResources":
        cores = max(1, os.cpu_count() or 1)
        ram_mb = 0
        try:
            pages = os.sysconf("SC_PHYS_PAGES")
            page_size = os.sysconf("SC_PAGE_SIZE")
            ram_mb = int(pages * page_size / (1024 * 1024))
        except (AttributeError, OSError, ValueError):
            pass
        gpu_available = False
        gpu_memory_mb = 0
        # Optional CUDA discovery only. Android mobile GPUs generally do not
        # expose a safe, portable compute-memory API to Python.
        try:
            import torch  # type: ignore
            if torch.cuda.is_available():
                gpu_available = True
                gpu_memory_mb = int(torch.cuda.get_device_properties(0).total_memory / (1024 * 1024))
        except (ImportError, RuntimeError, AttributeError):
            pass
        return cls(cores, ram_mb, gpu_available, gpu_memory_mb)


@dataclass(frozen=True)
class ResourceBudget:
    effort: int
    cpu_workers: int
    ram_budget_mb: int
    gpu_budget_mb: int
    parallel_workers: int
    profile: str
    explanation: str

    def to_dict(self) -> dict:
        return asdict(self)


class ResourceAllocator:
    """Assigns a logical budget, never reserves or overcommits physical devices."""

    def __init__(self, resources: SystemResources | None = None) -> None:
        self.resources = resources or SystemResources.detect()

    @staticmethod
    def estimate_effort(task: str) -> int:
        text = task.casefold()
        score = 1
        weighted = {
            2: ("explain", "summarize", "search", "find", "compare", "review", "explique", "resuma", "pesquise", "compare", "revise"),
            3: ("write", "create", "implement", "code", "debug", "analyze", "design", "escreva", "crie", "criar", "implemente", "implementar", "programe", "programa", "depure", "analise", "analisar", "desenhe"),
            4: ("architecture", "refactor", "migrate", "integrate", "optimize", "multi-file", "arquitetura", "refatore", "migração", "integre", "otimize", "multiplos arquivos"),
            5: ("entire", "complete system", "production", "end-to-end", "from scratch", "security audit", "sistema completo", "ponta a ponta", "do zero", "auditoria de segurança"),
        }
        for weight, terms in weighted.items():
            if any(term in text for term in terms):
                score = max(score, weight)
        if len(text.split()) > 35:
            score = min(5, score + 1)
        return score

    def allocate(self, task: str, effort: int | None = None) -> ResourceBudget:
        level = max(1, min(5, effort if effort is not None else self.estimate_effort(task)))
        cores = max(1, self.resources.cpu_cores)
        # Keep one core available where possible, so the phone/UI remains responsive.
        usable_cores = max(1, cores - 1) if cores > 2 else cores
        cpu_workers = max(1, min(usable_cores, 1 + (level - 1) * usable_cores // 4))
        ram = self.resources.ram_mb
        ram_budget = round(ram * (0.10 + level * 0.08)) if ram else 0
        gpu_budget = int(self.resources.gpu_memory_mb * (0.10 + level * 0.10)) if self.resources.gpu_available else 0
        parallel = min(9, max(1, level + 1), cpu_workers * 3)
        labels = {1: "mínimo", 2: "leve", 3: "moderado", 4: "alto", 5: "máximo"}
        return ResourceBudget(
            effort=level,
            cpu_workers=cpu_workers,
            ram_budget_mb=ram_budget,
            gpu_budget_mb=gpu_budget,
            parallel_workers=parallel,
            profile=labels[level],
            explanation=(
                "Orçamento lógico; não reserva hardware. "
                "GPU só é contabilizada quando o runtime consegue detectá-la. "
                "Armazenamento não é particionado."
            ),
        )
