"""Unit tests for TicketManagementAgent."""

from datetime import date

import pytest

from src.agents.ticket_management import TicketManagementAgent
from src.models.enums import Category, Priority, Status
from src.models.ticket import Ticket
from src.store.memory_store import MemoryStore


class TestTicketManagementAgentCreate:
    """Tests for TicketManagementAgent.create()."""

    def test_create_returns_success_result(self, memory_store: MemoryStore) -> None:
        """Create should return AgentResult with success=True."""
        agent = TicketManagementAgent(memory_store)
        result = agent.create(
            title="Test Ticket",
            description="Test description",
            category=Category.ACCOUNT_ISSUE,
            priority=Priority.MEDIUM,
        )
        assert result.success is True
        assert "created" in result.message.lower()

    def test_create_generates_sequential_ids(self, memory_store: MemoryStore) -> None:
        """Create should generate IDs in TKT-001, TKT-002 format."""
        agent = TicketManagementAgent(memory_store)
        result1 = agent.create(
            title="First",
            description="First ticket",
            category=Category.SERVICE_REQUEST,
            priority=Priority.LOW,
        )
        result2 = agent.create(
            title="Second",
            description="Second ticket",
            category=Category.CARD_ISSUE,
            priority=Priority.HIGH,
        )
        assert result1.data.ticket_id == "TKT-001"
        assert result2.data.ticket_id == "TKT-002"

    def test_create_sets_default_status_open(self, memory_store: MemoryStore) -> None:
        """Create should set status to OPEN by default."""
        agent = TicketManagementAgent(memory_store)
        result = agent.create(
            title="New Ticket",
            description="Description",
            category=Category.ACCOUNT_ISSUE,
            priority=Priority.MEDIUM,
        )
        assert result.data.status == Status.OPEN

    def test_create_saves_ticket_to_store(self, memory_store: MemoryStore) -> None:
        """Create should persist ticket in store."""
        agent = TicketManagementAgent(memory_store)
        result = agent.create(
            title="Persistent Ticket",
            description="Should be saved",
            category=Category.FRAUD_DISPUTE,
            priority=Priority.HIGH,
        )
        stored = memory_store.get_ticket(result.data.ticket_id)
        assert stored is not None
        assert stored.title == "Persistent Ticket"

    def test_create_with_follow_up_date(self, memory_store: MemoryStore) -> None:
        """Create should accept optional follow_up_date."""
        agent = TicketManagementAgent(memory_store)
        follow_up = date(2024, 2, 15)
        result = agent.create(
            title="Follow-up Required",
            description="Needs follow-up",
            category=Category.SERVICE_REQUEST,
            priority=Priority.MEDIUM,
            follow_up_date=follow_up,
        )
        assert result.data.follow_up_date == follow_up

    def test_create_returns_ticket_in_data(self, memory_store: MemoryStore) -> None:
        """Create should return the created Ticket in result.data."""
        agent = TicketManagementAgent(memory_store)
        result = agent.create(
            title="Test",
            description="Test",
            category=Category.CARD_ISSUE,
            priority=Priority.LOW,
        )
        assert isinstance(result.data, Ticket)
        assert result.data.title == "Test"
        assert result.data.category == Category.CARD_ISSUE


class TestTicketManagementAgentGet:
    """Tests for TicketManagementAgent.get()."""

    def test_get_returns_ticket_by_id(self, populated_store: MemoryStore) -> None:
        """Get should return ticket when ID exists."""
        agent = TicketManagementAgent(populated_store)
        result = agent.get("TKT-001")
        assert result.success is True
        assert result.data.ticket_id == "TKT-001"

    def test_get_returns_failure_for_nonexistent(
        self, memory_store: MemoryStore
    ) -> None:
        """Get should return failure when ID not found."""
        agent = TicketManagementAgent(memory_store)
        result = agent.get("TKT-999")
        assert result.success is False
        assert "not found" in result.message.lower()


class TestTicketManagementAgentList:
    """Tests for TicketManagementAgent.list()."""

    def test_list_returns_all_tickets(self, populated_store: MemoryStore) -> None:
        """List should return all tickets."""
        agent = TicketManagementAgent(populated_store)
        result = agent.list()
        assert result.success is True
        assert len(result.data) == 4

    def test_list_returns_empty_list_when_no_tickets(
        self, memory_store: MemoryStore
    ) -> None:
        """List should return empty list when store is empty."""
        agent = TicketManagementAgent(memory_store)
        result = agent.list()
        assert result.success is True
        assert result.data == []


class TestTicketManagementAgentFilter:
    """Tests for TicketManagementAgent.filter()."""

    def test_filter_by_status(self, populated_store: MemoryStore) -> None:
        """Filter should return only tickets matching status."""
        agent = TicketManagementAgent(populated_store)
        result = agent.filter(status=Status.RESOLVED)
        assert result.success is True
        assert len(result.data) == 1
        assert all(t.status == Status.RESOLVED for t in result.data)

    def test_filter_by_category(self, populated_store: MemoryStore) -> None:
        """Filter should return only tickets matching category."""
        agent = TicketManagementAgent(populated_store)
        result = agent.filter(category=Category.FRAUD_DISPUTE)
        assert result.success is True
        assert len(result.data) == 2
        assert all(t.category == Category.FRAUD_DISPUTE for t in result.data)

    def test_filter_by_priority(self, populated_store: MemoryStore) -> None:
        """Filter should return only tickets matching priority."""
        agent = TicketManagementAgent(populated_store)
        result = agent.filter(priority=Priority.HIGH)
        assert result.success is True
        assert len(result.data) == 2
        assert all(t.priority == Priority.HIGH for t in result.data)

    def test_filter_with_no_matches(self, memory_store: MemoryStore) -> None:
        """Filter should return empty list when no matches."""
        agent = TicketManagementAgent(memory_store)
        result = agent.filter(status=Status.RESOLVED)
        assert result.success is True
        assert result.data == []


class TestTicketManagementAgentUpdate:
    """Tests for TicketManagementAgent.update()."""

    def test_update_modifies_ticket(self, populated_store: MemoryStore) -> None:
        """Update should modify specified fields."""
        agent = TicketManagementAgent(populated_store)
        result = agent.update(
            ticket_id="TKT-001",
            title="Updated Title",
            priority=Priority.HIGH,
        )
        assert result.success is True
        assert result.data.title == "Updated Title"
        assert result.data.priority == Priority.HIGH

    def test_update_returns_failure_for_nonexistent(
        self, memory_store: MemoryStore
    ) -> None:
        """Update should return failure when ticket not found."""
        agent = TicketManagementAgent(memory_store)
        result = agent.update(ticket_id="TKT-999", title="New Title")
        assert result.success is False

    def test_update_preserves_unchanged_fields(
        self, populated_store: MemoryStore
    ) -> None:
        """Update should not modify fields not specified."""
        agent = TicketManagementAgent(populated_store)
        original = populated_store.get_ticket("TKT-001")
        original_category = original.category
        result = agent.update(ticket_id="TKT-001", title="New Title")
        assert result.data.category == original_category


class TestTicketManagementAgentResolve:
    """Tests for TicketManagementAgent.resolve()."""

    def test_resolve_changes_status_to_resolved(
        self, populated_store: MemoryStore
    ) -> None:
        """Resolve should set status to RESOLVED."""
        agent = TicketManagementAgent(populated_store)
        result = agent.resolve("TKT-001")
        assert result.success is True
        assert result.data.status == Status.RESOLVED

    def test_resolve_already_resolved_returns_warning(
        self, populated_store: MemoryStore
    ) -> None:
        """Resolve should warn if ticket already resolved."""
        agent = TicketManagementAgent(populated_store)
        result = agent.resolve("TKT-004")  # Already resolved
        assert result.success is True
        assert result.warning is not None
        assert "already" in result.warning.lower()

    def test_resolve_nonexistent_returns_failure(
        self, memory_store: MemoryStore
    ) -> None:
        """Resolve should return failure for nonexistent ticket."""
        agent = TicketManagementAgent(memory_store)
        result = agent.resolve("TKT-999")
        assert result.success is False


class TestTicketManagementAgentDelete:
    """Tests for TicketManagementAgent.delete()."""

    def test_delete_removes_ticket(self, populated_store: MemoryStore) -> None:
        """Delete should remove ticket from store."""
        agent = TicketManagementAgent(populated_store)
        result = agent.delete("TKT-001")
        assert result.success is True
        assert populated_store.get_ticket("TKT-001") is None

    def test_delete_returns_deleted_ticket(self, populated_store: MemoryStore) -> None:
        """Delete should return the deleted ticket in data."""
        agent = TicketManagementAgent(populated_store)
        result = agent.delete("TKT-001")
        assert result.data.ticket_id == "TKT-001"

    def test_delete_nonexistent_returns_failure(
        self, memory_store: MemoryStore
    ) -> None:
        """Delete should return failure for nonexistent ticket."""
        agent = TicketManagementAgent(memory_store)
        result = agent.delete("TKT-999")
        assert result.success is False
