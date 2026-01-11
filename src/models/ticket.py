"""Ticket and related data models."""

from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Optional

from .enums import Category, Priority, Status


@dataclass
class Ticket:
    """Represents a banking support ticket."""

    ticket_id: str
    title: str
    description: str
    category: Category
    priority: Priority
    status: Status = Status.OPEN
    follow_up_date: Optional[date] = None
    created_at: datetime = field(default_factory=datetime.now)

    def copy(self) -> "Ticket":
        """Create a copy of this ticket for snapshots."""
        return Ticket(
            ticket_id=self.ticket_id,
            title=self.title,
            description=self.description,
            category=self.category,
            priority=self.priority,
            status=self.status,
            follow_up_date=self.follow_up_date,
            created_at=self.created_at,
        )


@dataclass(frozen=True)
class DashboardMetrics:
    """Aggregated metrics for the operational dashboard."""

    open_count: int
    high_priority_count: int
    fraud_count: int
    resolved_count: int
