"""Unit tests for UndoRecoveryAgent."""

from datetime import datetime

import pytest

from src.agents.undo_recovery import UndoRecoveryAgent
from src.models.enums import Category, Priority, Status
from src.models.ticket import Ticket
from src.store.memory_store import MemoryStore


class TestUndoRecoveryAgentPush:
    """Tests for UndoRecoveryAgent.push()."""

    def test_push_records_action(self, memory_store: MemoryStore, sample_ticket: Ticket) -> None:
        """Push should record action in history."""
        agent = UndoRecoveryAgent(memory_store)
        result = agent.push("create", sample_ticket)
        assert result.success is True
        assert memory_store.history_depth() == 1

    def test_push_stores_ticket_snapshot(self, memory_store: MemoryStore, sample_ticket: Ticket) -> None:
        """Push should store ticket snapshot."""
        agent = UndoRecoveryAgent(memory_store)
        agent.push("update", sample_ticket)
        entry = memory_store.history[-1]
        assert entry.ticket_snapshot.ticket_id == sample_ticket.ticket_id

    def test_push_stores_action_type(self, memory_store: MemoryStore, sample_ticket: Ticket) -> None:
        """Push should store action type."""
        agent = UndoRecoveryAgent(memory_store)
        agent.push("delete", sample_ticket)
        entry = memory_store.history[-1]
        assert entry.action_type == "delete"


class TestUndoRecoveryAgentPop:
    """Tests for UndoRecoveryAgent.pop()."""

    def test_pop_returns_failure_when_empty(self, memory_store: MemoryStore) -> None:
        """Pop should return failure when no history."""
        agent = UndoRecoveryAgent(memory_store)
        result = agent.pop()
        assert result.success is False
        assert "no actions" in result.message.lower()

    def test_pop_undo_create_deletes_ticket(self, memory_store: MemoryStore, sample_ticket: Ticket) -> None:
        """Undo create should delete the ticket."""
        agent = UndoRecoveryAgent(memory_store)
        memory_store.save_ticket(sample_ticket)
        agent.push("create", sample_ticket)

        result = agent.pop()
        assert result.success is True
        assert memory_store.get_ticket(sample_ticket.ticket_id) is None

    def test_pop_undo_delete_restores_ticket(self, memory_store: MemoryStore, sample_ticket: Ticket) -> None:
        """Undo delete should restore the ticket."""
        agent = UndoRecoveryAgent(memory_store)
        agent.push("delete", sample_ticket)
        # Ticket was deleted, so not in store

        result = agent.pop()
        assert result.success is True
        restored = memory_store.get_ticket(sample_ticket.ticket_id)
        assert restored is not None
        assert restored.title == sample_ticket.title

    def test_pop_undo_update_restores_previous_state(self, memory_store: MemoryStore) -> None:
        """Undo update should restore previous ticket state."""
        agent = UndoRecoveryAgent(memory_store)

        # Original ticket
        original = Ticket(
            ticket_id="TKT-001",
            title="Original Title",
            description="Original",
            category=Category.ACCOUNT_ISSUE,
            priority=Priority.LOW,
        )

        # Push original state before update
        agent.push("update", original)

        # Simulate update happened - store has new version
        updated = Ticket(
            ticket_id="TKT-001",
            title="Updated Title",
            description="Original",
            category=Category.ACCOUNT_ISSUE,
            priority=Priority.HIGH,
        )
        memory_store.save_ticket(updated)

        # Undo should restore original
        result = agent.pop()
        assert result.success is True
        restored = memory_store.get_ticket("TKT-001")
        assert restored.title == "Original Title"
        assert restored.priority == Priority.LOW

    def test_pop_undo_resolve_restores_status(self, memory_store: MemoryStore) -> None:
        """Undo resolve should restore previous status."""
        agent = UndoRecoveryAgent(memory_store)

        # Original ticket with OPEN status
        original = Ticket(
            ticket_id="TKT-001",
            title="Test",
            description="Test",
            category=Category.SERVICE_REQUEST,
            priority=Priority.MEDIUM,
            status=Status.OPEN,
        )
        agent.push("resolve", original)

        # Simulate resolve happened
        resolved = Ticket(
            ticket_id="TKT-001",
            title="Test",
            description="Test",
            category=Category.SERVICE_REQUEST,
            priority=Priority.MEDIUM,
            status=Status.RESOLVED,
        )
        memory_store.save_ticket(resolved)

        # Undo should restore OPEN status
        result = agent.pop()
        assert result.success is True
        restored = memory_store.get_ticket("TKT-001")
        assert restored.status == Status.OPEN


class TestUndoRecoveryAgentCanUndo:
    """Tests for UndoRecoveryAgent.can_undo()."""

    def test_can_undo_returns_false_when_empty(self, memory_store: MemoryStore) -> None:
        """can_undo should return False when history is empty."""
        agent = UndoRecoveryAgent(memory_store)
        assert agent.can_undo() is False

    def test_can_undo_returns_true_with_history(self, memory_store: MemoryStore, sample_ticket: Ticket) -> None:
        """can_undo should return True when history has entries."""
        agent = UndoRecoveryAgent(memory_store)
        agent.push("create", sample_ticket)
        assert agent.can_undo() is True


class TestUndoRecoveryAgentGetHistoryDepth:
    """Tests for UndoRecoveryAgent.get_history_depth()."""

    def test_get_history_depth_returns_zero_when_empty(self, memory_store: MemoryStore) -> None:
        """get_history_depth should return 0 when empty."""
        agent = UndoRecoveryAgent(memory_store)
        assert agent.get_history_depth() == 0

    def test_get_history_depth_counts_entries(self, memory_store: MemoryStore, sample_ticket: Ticket) -> None:
        """get_history_depth should count all entries."""
        agent = UndoRecoveryAgent(memory_store)
        agent.push("create", sample_ticket)
        agent.push("update", sample_ticket)
        agent.push("resolve", sample_ticket)
        assert agent.get_history_depth() == 3
