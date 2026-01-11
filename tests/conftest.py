"""Pytest fixtures for BankAssist Ops CLI tests."""

from datetime import date, datetime

import pytest

from src.models.enums import Category, Priority, Status
from src.models.ticket import Ticket
from src.store.memory_store import MemoryStore


@pytest.fixture
def memory_store() -> MemoryStore:
    """Provide a fresh MemoryStore instance for each test."""
    return MemoryStore()


@pytest.fixture
def sample_ticket() -> Ticket:
    """Provide a sample ticket for testing."""
    return Ticket(
        ticket_id="TKT-001",
        title="Test Ticket",
        description="This is a test ticket description.",
        category=Category.ACCOUNT_ISSUE,
        priority=Priority.MEDIUM,
        status=Status.OPEN,
        follow_up_date=None,
        created_at=datetime(2024, 1, 15, 10, 30, 0),
    )


@pytest.fixture
def sample_ticket_with_followup() -> Ticket:
    """Provide a sample ticket with follow-up date for testing."""
    return Ticket(
        ticket_id="TKT-002",
        title="Follow-up Required",
        description="This ticket requires follow-up.",
        category=Category.FRAUD_DISPUTE,
        priority=Priority.HIGH,
        status=Status.OPEN,
        follow_up_date=date(2024, 1, 20),
        created_at=datetime(2024, 1, 15, 11, 0, 0),
    )


@pytest.fixture
def high_priority_fraud_ticket() -> Ticket:
    """Provide a high-priority fraud ticket for testing."""
    return Ticket(
        ticket_id="TKT-003",
        title="Suspicious Transaction",
        description="Customer reports unauthorized transaction.",
        category=Category.FRAUD_DISPUTE,
        priority=Priority.HIGH,
        status=Status.OPEN,
        follow_up_date=date(2024, 1, 16),
        created_at=datetime(2024, 1, 15, 9, 0, 0),
    )


@pytest.fixture
def resolved_ticket() -> Ticket:
    """Provide a resolved ticket for testing."""
    return Ticket(
        ticket_id="TKT-004",
        title="Resolved Issue",
        description="This issue has been resolved.",
        category=Category.SERVICE_REQUEST,
        priority=Priority.LOW,
        status=Status.RESOLVED,
        follow_up_date=None,
        created_at=datetime(2024, 1, 10, 14, 0, 0),
    )


@pytest.fixture
def populated_store(
    memory_store: MemoryStore,
    sample_ticket: Ticket,
    sample_ticket_with_followup: Ticket,
    high_priority_fraud_ticket: Ticket,
    resolved_ticket: Ticket,
) -> MemoryStore:
    """Provide a MemoryStore populated with sample tickets."""
    memory_store.save_ticket(sample_ticket)
    memory_store.save_ticket(sample_ticket_with_followup)
    memory_store.save_ticket(high_priority_fraud_ticket)
    memory_store.save_ticket(resolved_ticket)
    # Set counter to match saved tickets
    memory_store._id_counter = 4
    return memory_store
