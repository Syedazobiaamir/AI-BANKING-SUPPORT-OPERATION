"""Action entry for undo history."""

from dataclasses import dataclass, field
from datetime import datetime

from .ticket import Ticket


@dataclass
class ActionEntry:
    """Records an action for undo capability."""

    action_type: str  # "create", "update", "delete", "resolve"
    ticket_snapshot: Ticket
    timestamp: datetime = field(default_factory=datetime.now)
