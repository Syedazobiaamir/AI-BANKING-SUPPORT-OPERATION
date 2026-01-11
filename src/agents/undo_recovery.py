"""UndoRecoveryAgent - Track and restore system state for undo operations."""

from dataclasses import replace
from typing import Optional

from src.agents.base import AgentResult
from src.models.action_entry import ActionEntry
from src.models.enums import Status
from src.models.ticket import Ticket
from src.store.memory_store import MemoryStore


class UndoRecoveryAgent:
    """Manages undo history and state restoration.

    Responsibilities:
    - Track system state history for create/update/delete/resolve
    - Restore previous state on undo request
    - Provide undo capability status
    """

    def __init__(self, store: MemoryStore) -> None:
        """Initialize with memory store dependency."""
        self.store = store

    def push(self, action_type: str, ticket: Ticket) -> AgentResult:
        """Record an action for potential undo.

        Args:
            action_type: One of "create", "update", "delete", "resolve"
            ticket: Snapshot of ticket state before/for the action

        Returns:
            AgentResult with success=True on recording.
        """
        entry = ActionEntry(
            action_type=action_type,
            ticket_snapshot=ticket,
        )
        self.store.push_history(entry)
        return AgentResult(
            success=True,
            data=entry,
            message=f"Action '{action_type}' recorded for undo.",
        )

    def pop(self) -> AgentResult:
        """Undo the last recorded action.

        Returns:
            AgentResult with success=True and restored Ticket,
            or success=False if no actions to undo.
        """
        entry = self.store.pop_history()
        if entry is None:
            return AgentResult(
                success=False,
                data=None,
                message="No actions to undo.",
            )

        action_type = entry.action_type
        ticket = entry.ticket_snapshot

        # Restore based on action type
        if action_type == "create":
            # Undo create = delete the ticket
            self.store.delete_ticket(ticket.ticket_id)
            return AgentResult(
                success=True,
                data=ticket,
                message=f"Undid create: removed ticket {ticket.ticket_id}.",
            )

        elif action_type == "delete":
            # Undo delete = restore the ticket
            self.store.save_ticket(ticket)
            return AgentResult(
                success=True,
                data=ticket,
                message=f"Undid delete: restored ticket {ticket.ticket_id}.",
            )

        elif action_type == "update":
            # Undo update = restore previous state
            self.store.save_ticket(ticket)
            return AgentResult(
                success=True,
                data=ticket,
                message=f"Undid update: restored ticket {ticket.ticket_id} to previous state.",
            )

        elif action_type == "resolve":
            # Undo resolve = restore previous status
            self.store.save_ticket(ticket)
            return AgentResult(
                success=True,
                data=ticket,
                message=f"Undid resolve: restored ticket {ticket.ticket_id} status.",
            )

        return AgentResult(
            success=False,
            data=None,
            message=f"Unknown action type: {action_type}",
        )

    def can_undo(self) -> bool:
        """Check if there are actions that can be undone.

        Returns:
            True if undo history is not empty.
        """
        return self.store.history_depth() > 0

    def get_history_depth(self) -> int:
        """Get the number of actions in undo history.

        Returns:
            Number of undoable actions.
        """
        return self.store.history_depth()

    def peek_last_action(self) -> Optional[ActionEntry]:
        """Preview the last action without removing it.

        Returns:
            The last ActionEntry or None if history is empty.
        """
        if not self.store.history:
            return None
        return self.store.history[-1]
