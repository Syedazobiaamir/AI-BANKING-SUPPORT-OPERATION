"""InsightAgent - Generate operational metrics and dashboard data."""

from src.agents.base import AgentResult
from src.models.enums import Category, Priority, Status
from src.models.ticket import DashboardMetrics
from src.store.memory_store import MemoryStore


class InsightAgent:
    """Generates operational summaries and dashboard metrics.

    Responsibilities:
    - Count open, resolved, high-risk cases
    - Generate dashboard metrics
    - Produce operational summaries
    """

    def __init__(self, store: MemoryStore) -> None:
        """Initialize with memory store dependency."""
        self.store = store

    def get_dashboard(self) -> AgentResult:
        """Calculate dashboard metrics.

        Returns:
            AgentResult with DashboardMetrics containing:
            - open_count: Tickets with OPEN status
            - high_priority_count: Tickets with HIGH priority
            - fraud_count: Tickets with FRAUD_DISPUTE category
            - resolved_count: Tickets with RESOLVED status
        """
        tickets = self.store.get_all_tickets()

        open_count = sum(1 for t in tickets if t.status == Status.OPEN)
        high_priority_count = sum(1 for t in tickets if t.priority == Priority.HIGH)
        fraud_count = sum(1 for t in tickets if t.category == Category.FRAUD_DISPUTE)
        resolved_count = sum(1 for t in tickets if t.status == Status.RESOLVED)

        metrics = DashboardMetrics(
            open_count=open_count,
            high_priority_count=high_priority_count,
            fraud_count=fraud_count,
            resolved_count=resolved_count,
        )

        return AgentResult(
            success=True,
            data=metrics,
            message="Dashboard metrics calculated.",
        )

    def get_summary(self) -> AgentResult:
        """Generate a text summary of the current operational state.

        Returns:
            AgentResult with summary string.
        """
        dashboard_result = self.get_dashboard()
        metrics = dashboard_result.data

        total = metrics.open_count + metrics.resolved_count
        in_progress = sum(
            1 for t in self.store.get_all_tickets()
            if t.status == Status.IN_PROGRESS
        )

        summary_lines = [
            f"Total tickets: {total + in_progress}",
            f"Open: {metrics.open_count}",
            f"In Progress: {in_progress}",
            f"Resolved: {metrics.resolved_count}",
            f"High Priority: {metrics.high_priority_count}",
            f"Fraud/Dispute Cases: {metrics.fraud_count}",
        ]

        return AgentResult(
            success=True,
            data="\n".join(summary_lines),
            message="Summary generated.",
        )

    def get_category_breakdown(self) -> AgentResult:
        """Get ticket counts by category.

        Returns:
            AgentResult with dict of category -> count.
        """
        tickets = self.store.get_all_tickets()
        breakdown = {}

        for category in Category:
            count = sum(1 for t in tickets if t.category == category)
            breakdown[category.display] = count

        return AgentResult(
            success=True,
            data=breakdown,
            message="Category breakdown calculated.",
        )

    def get_priority_breakdown(self) -> AgentResult:
        """Get ticket counts by priority.

        Returns:
            AgentResult with dict of priority -> count.
        """
        tickets = self.store.get_all_tickets()
        breakdown = {}

        for priority in Priority:
            count = sum(1 for t in tickets if t.priority == priority)
            breakdown[priority.display] = count

        return AgentResult(
            success=True,
            data=breakdown,
            message="Priority breakdown calculated.",
        )
