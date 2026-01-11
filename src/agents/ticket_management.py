"""TicketManagementAgent - Core ticket CRUD operations."""

from dataclasses import replace
from datetime import date, datetime
from typing import Optional

from src.agents.base import AgentResult
from src.models.enums import Category, Priority, Status
from src.models.ticket import Ticket
from src.store.memory_store import MemoryStore


class TicketManagementAgent:
    """Manages ticket lifecycle: create, read, update, delete, resolve.

    All business logic for ticket operations lives here.
    CLI must NOT contain any ticket logic - only call this agent.
    """

    def __init__(self, store: MemoryStore) -> None:
        """Initialize with memory store dependency."""
        self.store = store

    def create(
        self,
        title: str,
        description: str,
        category: Category,
        priority: Priority,
        follow_up_date: Optional[date] = None,
    ) -> AgentResult:
        """Create a new support ticket with auto-generated ID.

        Returns:
            AgentResult with success=True and the created Ticket in data.
        """
        ticket_id = self.store.get_next_id()
        ticket = Ticket(
            ticket_id=ticket_id,
            title=title,
            description=description,
            category=category,
            priority=priority,
            status=Status.OPEN,
            follow_up_date=follow_up_date,
            created_at=datetime.now(),
        )
        self.store.save_ticket(ticket)
        return AgentResult(
            success=True,
            data=ticket,
            message=f"Ticket {ticket_id} created successfully.",
        )

    def get(self, ticket_id: str) -> AgentResult:
        """Retrieve a single ticket by ID.

        Returns:
            AgentResult with success=True and Ticket if found,
            or success=False if not found.
        """
        ticket = self.store.get_ticket(ticket_id)
        if ticket is None:
            return AgentResult(
                success=False,
                data=None,
                message=f"Ticket {ticket_id} not found.",
            )
        return AgentResult(
            success=True,
            data=ticket,
            message=f"Ticket {ticket_id} retrieved.",
        )

    def list(self) -> AgentResult:
        """List all tickets sorted by created_at descending.

        Returns:
            AgentResult with success=True and list of Tickets.
        """
        tickets = self.store.get_all_tickets()
        return AgentResult(
            success=True,
            data=tickets,
            message=f"Retrieved {len(tickets)} ticket(s).",
        )

    def filter(
        self,
        status: Optional[Status] = None,
        category: Optional[Category] = None,
        priority: Optional[Priority] = None,
    ) -> AgentResult:
        """Filter tickets by status, category, and/or priority.

        Returns:
            AgentResult with success=True and filtered list of Tickets.
        """
        tickets = self.store.get_all_tickets()

        if status is not None:
            tickets = [t for t in tickets if t.status == status]
        if category is not None:
            tickets = [t for t in tickets if t.category == category]
        if priority is not None:
            tickets = [t for t in tickets if t.priority == priority]

        return AgentResult(
            success=True,
            data=tickets,
            message=f"Found {len(tickets)} matching ticket(s).",
        )

    def update(
        self,
        ticket_id: str,
        title: Optional[str] = None,
        description: Optional[str] = None,
        category: Optional[Category] = None,
        priority: Optional[Priority] = None,
        follow_up_date: Optional[date] = None,
    ) -> AgentResult:
        """Update ticket fields. Only specified fields are modified.

        Returns:
            AgentResult with success=True and updated Ticket,
            or success=False if ticket not found.
        """
        ticket = self.store.get_ticket(ticket_id)
        if ticket is None:
            return AgentResult(
                success=False,
                data=None,
                message=f"Ticket {ticket_id} not found.",
            )

        # Build update kwargs for fields that were provided
        updates = {}
        if title is not None:
            updates["title"] = title
        if description is not None:
            updates["description"] = description
        if category is not None:
            updates["category"] = category
        if priority is not None:
            updates["priority"] = priority
        if follow_up_date is not None:
            updates["follow_up_date"] = follow_up_date

        if updates:
            updated_ticket = replace(ticket, **updates)
            self.store.save_ticket(updated_ticket)
            return AgentResult(
                success=True,
                data=updated_ticket,
                message=f"Ticket {ticket_id} updated successfully.",
            )

        return AgentResult(
            success=True,
            data=ticket,
            message=f"No changes made to ticket {ticket_id}.",
        )

    def resolve(self, ticket_id: str) -> AgentResult:
        """Mark ticket as resolved.

        Returns:
            AgentResult with success=True and resolved Ticket,
            warning if already resolved, or success=False if not found.
        """
        ticket = self.store.get_ticket(ticket_id)
        if ticket is None:
            return AgentResult(
                success=False,
                data=None,
                message=f"Ticket {ticket_id} not found.",
            )

        warning = None
        if ticket.status == Status.RESOLVED:
            warning = f"Ticket {ticket_id} was already resolved."

        resolved_ticket = replace(ticket, status=Status.RESOLVED)
        self.store.save_ticket(resolved_ticket)

        return AgentResult(
            success=True,
            data=resolved_ticket,
            message=f"Ticket {ticket_id} resolved.",
            warning=warning,
        )

    def delete(self, ticket_id: str) -> AgentResult:
        """Delete a ticket from the store.

        Returns:
            AgentResult with success=True and deleted Ticket snapshot,
            or success=False if not found.
        """
        ticket = self.store.get_ticket(ticket_id)
        if ticket is None:
            return AgentResult(
                success=False,
                data=None,
                message=f"Ticket {ticket_id} not found.",
            )

        self.store.delete_ticket(ticket_id)
        return AgentResult(
            success=True,
            data=ticket,
            message=f"Ticket {ticket_id} deleted.",
        )
