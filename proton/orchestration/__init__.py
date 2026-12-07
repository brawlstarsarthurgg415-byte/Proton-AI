"""Multi-agent orchestration primitives for Proton.

The first release provides deterministic planning and resource budgeting.
Actual model-backed worker execution is supplied through injected adapters.
"""
from .pipeline import OrchestrationPipeline, TaskReport
from .resources import ResourceAllocator, ResourceBudget, SystemResources
from .planner import TaskPlanner, TaskPlan

__all__ = [
    "OrchestrationPipeline", "TaskReport", "ResourceAllocator",
    "ResourceBudget", "SystemResources", "TaskPlanner", "TaskPlan",
]
