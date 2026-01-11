"""JSON file storage for persistence between sessions."""

import json
from datetime import date, datetime
from pathlib import Path
from typing import Optional

from src.models.action_entry import ActionEntry
from src.models.enums import Category, Priority, Status
from src.models.ticket import Ticket


class JsonStore:
    """JSON file-based storage for tickets and undo history."""

    MAX_HISTORY_SIZE = 100

    def __init__(self, data_file: str = "tickets.json") -> None:
        """Initialize store with file path."""
        self.data_file = Path(data_file)
        self.tickets: dict[str, Ticket] = {}
        self.history: list[ActionEntry] = []
        self._id_counter: int = 0
        self._load()

    def _load(self) -> None:
        """Load data from JSON file."""
        if not self.data_file.exists():
            return

        try:
            with open(self.data_file, "r") as f:
                data = json.load(f)

            self._id_counter = data.get("id_counter", 0)

            for t in data.get("tickets", []):
                ticket = Ticket(
                    ticket_id=t["ticket_id"],
                    title=t["title"],
                    description=t["description"],
                    category=Category(t["category"]),
                    priority=Priority(t["priority"]),
                    status=Status(t["status"]),
                    follow_up_date=date.fromisoformat(t["follow_up_date"]) if t.get("follow_up_date") else None,
                    created_at=datetime.fromisoformat(t["created_at"]),
                )
                self.tickets[ticket.ticket_id] = ticket

        except (json.JSONDecodeError, KeyError):
            pass

    def _save(self) -> None:
        """Save data to JSON file."""
        data = {
            "id_counter": self._id_counter,
            "tickets": [
                {
                    "ticket_id": t.ticket_id,
                    "title": t.title,
                    "description": t.description,
                    "category": t.category.value,
                    "priority": t.priority.value,
                    "status": t.status.value,
                    "follow_up_date": t.follow_up_date.isoformat() if t.follow_up_date else None,
                    "created_at": t.created_at.isoformat(),
                }
                for t in self.tickets.values()
            ],
        }

        with open(self.data_file, "w") as f:
            json.dump(data, f, indent=2)

    def get_next_id(self) -> str:
        """Generate next ticket ID in TKT-001 format."""
        self._id_counter += 1
        self._save()
        return f"TKT-{self._id_counter:03d}"

    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        """Retrieve ticket by ID or None if not found."""
        return self.tickets.get(ticket_id)

    def save_ticket(self, ticket: Ticket) -> None:
        """Save or update a ticket."""
        self.tickets[ticket.ticket_id] = ticket
        self._save()

    def delete_ticket(self, ticket_id: str) -> bool:
        """Remove ticket by ID. Returns True if deleted."""
        if ticket_id in self.tickets:
            del self.tickets[ticket_id]
            self._save()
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
