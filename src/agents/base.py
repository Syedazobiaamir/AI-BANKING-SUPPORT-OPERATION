"""Base classes for Subagents."""

from dataclasses import dataclass
from typing import Any, Optional


@dataclass
class AgentResult:
    """Standard result type returned by all Subagent methods.

    Subagents MUST NOT print directly - return AgentResult for CLI to render.
    """

    success: bool
    data: Any  # Ticket, list[Ticket], DashboardMetrics, etc.
    message: str  # Human-readable message for renderer
    warning: Optional[str] = None  # Optional warning (e.g., fraud delete)
