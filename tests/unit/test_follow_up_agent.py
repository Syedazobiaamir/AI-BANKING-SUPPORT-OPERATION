"""Unit tests for FollowUpAgent."""

from datetime import date, timedelta

import pytest

from src.agents.follow_up import FollowUpAgent
from src.models.enums import Category, Priority, Status
from src.models.ticket import Ticket
from src.store.memory_store import MemoryStore


@pytest.fixture
def today() -> date:
    """Get today's date for testing."""
    return date.today()


@pytest.fixture
def store_with_follow_ups(memory_store: MemoryStore, today: date) -> MemoryStore:
    """Create store with tickets having various follow-up dates."""
    # Overdue ticket (yesterday)
    overdue = Ticket(
        ticket_id="TKT-001",
        title="Overdue",
        description="Overdue ticket",
        category=Category.ACCOUNT_ISSUE,
        priority=Priority.HIGH,
        status=Status.OPEN,
        follow_up_date=today - timedelta(days=2),
    )

    # Due today
    due_today = Ticket(
        ticket_id="TKT-002",
        title="Due Today",
        description="Due today",
        category=Category.CARD_ISSUE,
        priority=Priority.MEDIUM,
        status=Status.OPEN,
        follow_up_date=today,
    )

    # Upcoming (in 3 days)
    upcoming = Ticket(
        ticket_id="TKT-003",
        title="Upcoming",
        description="Upcoming ticket",
        category=Category.SERVICE_REQUEST,
        priority=Priority.LOW,
        status=Status.OPEN,
        follow_up_date=today + timedelta(days=3),
    )

    # Far future (in 10 days)
    far_future = Ticket(
        ticket_id="TKT-004",
        title="Far Future",
        description="Far future ticket",
        category=Category.FRAUD_DISPUTE,
        priority=Priority.HIGH,
        status=Status.OPEN,
        follow_up_date=today + timedelta(days=10),
    )

    # Resolved with follow-up (should be excluded)
    resolved = Ticket(
        ticket_id="TKT-005",
        title="Resolved",
        description="Resolved ticket",
        category=Category.SERVICE_REQUEST,
        priority=Priority.LOW,
        status=Status.RESOLVED,
        follow_up_date=today + timedelta(days=1),
    )

    # No follow-up date
    no_follow_up = Ticket(
        ticket_id="TKT-006",
        title="No Follow-up",
        description="No follow-up",
        category=Category.ACCOUNT_ISSUE,
        priority=Priority.MEDIUM,
        status=Status.OPEN,
    )

    for ticket in [overdue, due_today, upcoming, far_future, resolved, no_follow_up]:
        memory_store.save_ticket(ticket)

    return memory_store


class TestFollowUpAgentGetUpcoming:
    """Tests for FollowUpAgent.get_upcoming()."""

    def test_get_upcoming_returns_tickets_within_days(
        self, store_with_follow_ups: MemoryStore, today: date
    ) -> None:
        """get_upcoming should return tickets within specified days."""
        agent = FollowUpAgent(store_with_follow_ups)
        result = agent.get_upcoming(days_ahead=7)
        assert result.success is True
        # Should include due_today and upcoming (not far_future, not resolved)
        assert len(result.data) == 2

    def test_get_upcoming_excludes_resolved(
        self, store_with_follow_ups: MemoryStore
    ) -> None:
        """get_upcoming should exclude resolved tickets."""
        agent = FollowUpAgent(store_with_follow_ups)
        result = agent.get_upcoming(days_ahead=30)
        ticket_ids = [t.ticket_id for t in result.data]
        assert "TKT-005" not in ticket_ids  # Resolved ticket

    def test_get_upcoming_excludes_overdue(
        self, store_with_follow_ups: MemoryStore
    ) -> None:
        """get_upcoming should exclude overdue tickets."""
        agent = FollowUpAgent(store_with_follow_ups)
        result = agent.get_upcoming(days_ahead=7)
        ticket_ids = [t.ticket_id for t in result.data]
        assert "TKT-001" not in ticket_ids  # Overdue ticket

    def test_get_upcoming_sorted_by_date(
        self, store_with_follow_ups: MemoryStore
    ) -> None:
        """get_upcoming should return tickets sorted by follow-up date."""
        agent = FollowUpAgent(store_with_follow_ups)
        result = agent.get_upcoming(days_ahead=30)
        dates = [t.follow_up_date for t in result.data]
        assert dates == sorted(dates)


class TestFollowUpAgentGetOverdue:
    """Tests for FollowUpAgent.get_overdue()."""

    def test_get_overdue_returns_past_dates(
        self, store_with_follow_ups: MemoryStore
    ) -> None:
        """get_overdue should return tickets with past follow-up dates."""
        agent = FollowUpAgent(store_with_follow_ups)
        result = agent.get_overdue()
        assert result.success is True
        assert len(result.data) == 1
        assert result.data[0].ticket_id == "TKT-001"

    def test_get_overdue_excludes_resolved(
        self, store_with_follow_ups: MemoryStore, today: date
    ) -> None:
        """get_overdue should exclude resolved tickets."""
        agent = FollowUpAgent(store_with_follow_ups)
        # Add an overdue resolved ticket
        overdue_resolved = Ticket(
            ticket_id="TKT-007",
            title="Overdue Resolved",
            description="Should be excluded",
            category=Category.SERVICE_REQUEST,
            priority=Priority.LOW,
            status=Status.RESOLVED,
            follow_up_date=today - timedelta(days=5),
        )
        store_with_follow_ups.save_ticket(overdue_resolved)

        result = agent.get_overdue()
        ticket_ids = [t.ticket_id for t in result.data]
        assert "TKT-007" not in ticket_ids

    def test_get_overdue_empty_when_none(self, memory_store: MemoryStore) -> None:
        """get_overdue should return empty list when no overdue tickets."""
        agent = FollowUpAgent(memory_store)
        result = agent.get_overdue()
        assert result.success is True
        assert result.data == []


class TestFollowUpAgentSetFollowUp:
    """Tests for FollowUpAgent.set_follow_up()."""

    def test_set_follow_up_updates_date(
        self, populated_store: MemoryStore
    ) -> None:
        """set_follow_up should update ticket's follow-up date."""
        agent = FollowUpAgent(populated_store)
        new_date = date(2024, 6, 15)
        result = agent.set_follow_up("TKT-001", new_date)
        assert result.success is True
        assert result.data.follow_up_date == new_date

    def test_set_follow_up_fails_for_nonexistent(
        self, memory_store: MemoryStore
    ) -> None:
        """set_follow_up should fail for nonexistent ticket."""
        agent = FollowUpAgent(memory_store)
        result = agent.set_follow_up("TKT-999", date.today())
        assert result.success is False


class TestFollowUpAgentClearFollowUp:
    """Tests for FollowUpAgent.clear_follow_up()."""

    def test_clear_follow_up_removes_date(
        self, populated_store: MemoryStore
    ) -> None:
        """clear_follow_up should set follow_up_date to None."""
        agent = FollowUpAgent(populated_store)
        # TKT-002 has a follow-up date
        result = agent.clear_follow_up("TKT-002")
        assert result.success is True
        assert result.data.follow_up_date is None

    def test_clear_follow_up_fails_for_nonexistent(
        self, memory_store: MemoryStore
    ) -> None:
        """clear_follow_up should fail for nonexistent ticket."""
        agent = FollowUpAgent(memory_store)
        result = agent.clear_follow_up("TKT-999")
        assert result.success is False
