"""FollowUpAgent - Manage follow-up dates and reminders."""

from dataclasses import replace
from datetime import date
from typing import Optional

from src.agents.base import AgentResult
from src.models.enums import Status
from src.models.ticket import Ticket
from src.store.memory_store import MemoryStore


class FollowUpAgent:
    """Manages follow-up dates and reminder notifications.

    Responsibilities:
    - Identify upcoming follow-up reminders
    - Identify overdue follow-up cases
    - Set and clear follow-up dates
    """

    def __init__(self, store: MemoryStore) -> None:
        """Initialize with memory store dependency."""
        self.store = store

    def get_upcoming(self, days_ahead: int = 7) -> AgentResult:
        """Get tickets with follow-up dates in the next N days.

        Args:
            days_ahead: Number of days to look ahead (default 7)

        Returns:
            AgentResult with list of upcoming tickets.
        """
        today = date.today()
        tickets = self.store.get_all_tickets()

        upcoming = [
            t for t in tickets
            if t.follow_up_date is not None
            and t.status != Status.RESOLVED
            and today <= t.follow_up_date <= date.fromordinal(today.toordinal() + days_ahead)
        ]

        # Sort by follow-up date (soonest first)
        upcoming.sort(key=lambda t: t.follow_up_date)

        return AgentResult(
            success=True,
            data=upcoming,
            message=f"Found {len(upcoming)} upcoming follow-up(s) in the next {days_ahead} days.",
        )

    def get_overdue(self) -> AgentResult:
        """Get tickets with overdue follow-up dates.

        Returns:
            AgentResult with list of overdue tickets.
        """
        today = date.today()
        tickets = self.store.get_all_tickets()

        overdue = [
            t for t in tickets
            if t.follow_up_date is not None
            and t.status != Status.RESOLVED
            and t.follow_up_date < today
        ]

        # Sort by follow-up date (most overdue first)
        overdue.sort(key=lambda t: t.follow_up_date)

        return AgentResult(
            success=True,
            data=overdue,
            message=f"Found {len(overdue)} overdue follow-up(s).",
        )

    def set_follow_up(self, ticket_id: str, follow_up_date: date) -> AgentResult:
        """Set or update follow-up date for a ticket.

        Returns:
            AgentResult with updated ticket or failure if not found.
        """
        ticket = self.store.get_ticket(ticket_id)
        if ticket is None:
            return AgentResult(
                success=False,
                data=None,
                message=f"Ticket {ticket_id} not found.",
            )

        updated = replace(ticket, follow_up_date=follow_up_date)
        self.store.save_ticket(updated)

        return AgentResult(
            success=True,
            data=updated,
            message=f"Follow-up date set to {follow_up_date.isoformat()} for {ticket_id}.",
        )

    def clear_follow_up(self, ticket_id: str) -> AgentResult:
        """Clear the follow-up date for a ticket.

        Returns:
            AgentResult with updated ticket or failure if not found.
        """
        ticket = self.store.get_ticket(ticket_id)
        if ticket is None:
            return AgentResult(
                success=False,
                data=None,
                message=f"Ticket {ticket_id} not found.",
            )

        updated = replace(ticket, follow_up_date=None)
        self.store.save_ticket(updated)

        return AgentResult(
            success=True,
            data=updated,
            message=f"Follow-up date cleared for {ticket_id}.",
        )

    def get_all_with_follow_up(self) -> AgentResult:
        """Get all tickets that have follow-up dates set.

        Returns:
            AgentResult with list of tickets with follow-up dates.
        """
        tickets = self.store.get_all_tickets()
        with_follow_up = [t for t in tickets if t.follow_up_date is not None]
        with_follow_up.sort(key=lambda t: t.follow_up_date)

        return AgentResult(
            success=True,
            data=with_follow_up,
            message=f"Found {len(with_follow_up)} ticket(s) with follow-up dates.",
        )
