"""Unit tests for FraudSupportAgent."""

import pytest

from src.agents.fraud_support import FraudSupportAgent
from src.models.enums import Category, Priority, Status
from src.models.ticket import Ticket
from src.store.memory_store import MemoryStore


class TestFraudSupportAgentShouldEscalate:
    """Tests for FraudSupportAgent.should_escalate()."""

    def test_should_escalate_returns_true_for_fraud_dispute(
        self, sample_ticket_with_followup: Ticket
    ) -> None:
        """Should return True for FRAUD_DISPUTE category."""
        agent = FraudSupportAgent()
        result = agent.should_escalate(sample_ticket_with_followup)
        assert result is True

    def test_should_escalate_returns_false_for_account_issue(
        self, sample_ticket: Ticket
    ) -> None:
        """Should return False for ACCOUNT_ISSUE category."""
        agent = FraudSupportAgent()
        result = agent.should_escalate(sample_ticket)
        assert result is False

    def test_should_escalate_returns_false_for_card_issue(
        self, memory_store: MemoryStore
    ) -> None:
        """Should return False for CARD_ISSUE category."""
        agent = FraudSupportAgent()
        ticket = Ticket(
            ticket_id="TKT-TEST",
            title="Card Problem",
            description="Card not working",
            category=Category.CARD_ISSUE,
            priority=Priority.MEDIUM,
        )
        result = agent.should_escalate(ticket)
        assert result is False

    def test_should_escalate_returns_false_for_service_request(
        self, resolved_ticket: Ticket
    ) -> None:
        """Should return False for SERVICE_REQUEST category."""
        agent = FraudSupportAgent()
        result = agent.should_escalate(resolved_ticket)
        assert result is False


class TestFraudSupportAgentGetDeleteWarning:
    """Tests for FraudSupportAgent.get_delete_warning()."""

    def test_get_delete_warning_returns_message_for_fraud(
        self, high_priority_fraud_ticket: Ticket
    ) -> None:
        """Should return warning message for fraud tickets."""
        agent = FraudSupportAgent()
        result = agent.get_delete_warning(high_priority_fraud_ticket)
        assert result is not None
        assert "fraud" in result.lower() or "dispute" in result.lower()

    def test_get_delete_warning_returns_none_for_non_fraud(
        self, sample_ticket: Ticket
    ) -> None:
        """Should return None for non-fraud tickets."""
        agent = FraudSupportAgent()
        result = agent.get_delete_warning(sample_ticket)
        assert result is None

    def test_get_delete_warning_returns_none_for_service_request(
        self, resolved_ticket: Ticket
    ) -> None:
        """Should return None for service request tickets."""
        agent = FraudSupportAgent()
        result = agent.get_delete_warning(resolved_ticket)
        assert result is None


class TestFraudSupportAgentEscalateToHighPriority:
    """Tests for FraudSupportAgent.escalate_to_high_priority()."""

    def test_escalate_sets_high_priority(
        self, sample_ticket_with_followup: Ticket
    ) -> None:
        """Should set ticket priority to HIGH."""
        agent = FraudSupportAgent()
        escalated = agent.escalate_to_high_priority(sample_ticket_with_followup)
        assert escalated.priority == Priority.HIGH

    def test_escalate_preserves_other_fields(
        self, sample_ticket_with_followup: Ticket
    ) -> None:
        """Should preserve all other ticket fields."""
        agent = FraudSupportAgent()
        original_title = sample_ticket_with_followup.title
        original_id = sample_ticket_with_followup.ticket_id
        escalated = agent.escalate_to_high_priority(sample_ticket_with_followup)
        assert escalated.title == original_title
        assert escalated.ticket_id == original_id

    def test_escalate_already_high_priority_remains_high(
        self, high_priority_fraud_ticket: Ticket
    ) -> None:
        """Should keep priority HIGH if already HIGH."""
        agent = FraudSupportAgent()
        escalated = agent.escalate_to_high_priority(high_priority_fraud_ticket)
        assert escalated.priority == Priority.HIGH
