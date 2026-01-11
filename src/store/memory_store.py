"""In-memory storage for Phase I - no persistence."""

from typing import Optional

from src.models.action_entry import ActionEntry
from src.models.ticket import Ticket


class MemoryStore:
    """In-memory storage for tickets and undo history."""

    MAX_HISTORY_SIZE = 100

    def __init__(self) -> None:
        """Initialize empty store."""
        self.tickets: dict[str, Ticket] = {}
        self.history: list[ActionEntry] = []
        self._id_counter: int = 0

    def get_next_id(self) -> str:
        """Generate next ticket ID in TKT-001 format."""
        self._id_counter += 1
        return f"TKT-{self._id_counter:03d}"

    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        """Retrieve ticket by ID or None if not found."""
        return self.tickets.get(ticket_id)

    def save_ticket(self, ticket: Ticket) -> None:
        """Save or update a ticket."""
        self.tickets[ticket.ticket_id] = ticket

    def delete_ticket(self, ticket_id: str) -> bool:
        """Remove ticket by ID. Returns True if deleted."""
        if ticket_id in self.tickets:
            del self.tickets[ticket_id]
            return True
        return False

    def get_all_tickets(self) -> list[Ticket]:
        """Get all tickets sorted by created_at descending."""
        return sorted(
            self.tickets.values(),
            key=lambda t: t.created_at,
            reverse=True,
        )

    def push_history(self, entry: ActionEntry) -> None:
        """Add action to undo stack (max 100 entries)."""
        self.history.append(entry)
        if len(self.history) > self.MAX_HISTORY_SIZE:
            self.history.pop(0)

    def pop_history(self) -> Optional[ActionEntry]:
        """Remove and return last action from undo stack."""
        return self.history.pop() if self.history else None

    def history_depth(self) -> int:
        """Return number of actions in undo history."""
        return len(self.history)
