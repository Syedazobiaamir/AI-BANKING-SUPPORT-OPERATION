"""Unit tests for InsightAgent."""

import pytest

from src.agents.insight import InsightAgent
from src.models.enums import Category, Priority, Status
from src.models.ticket import DashboardMetrics, Ticket
from src.store.memory_store import MemoryStore


class TestInsightAgentGetDashboard:
    """Tests for InsightAgent.get_dashboard()."""

    def test_get_dashboard_returns_metrics(self, populated_store: MemoryStore) -> None:
        """get_dashboard should return DashboardMetrics."""
        agent = InsightAgent(populated_store)
        result = agent.get_dashboard()
        assert result.success is True
        assert isinstance(result.data, DashboardMetrics)

    def test_get_dashboard_counts_open_tickets(self, populated_store: MemoryStore) -> None:
        """get_dashboard should count open tickets."""
        agent = InsightAgent(populated_store)
        result = agent.get_dashboard()
        # populated_store has 3 OPEN and 1 RESOLVED
        assert result.data.open_count == 3

    def test_get_dashboard_counts_high_priority(self, populated_store: MemoryStore) -> None:
        """get_dashboard should count high priority tickets."""
        agent = InsightAgent(populated_store)
        result = agent.get_dashboard()
        # populated_store has 2 HIGH priority
        assert result.data.high_priority_count == 2

    def test_get_dashboard_counts_fraud(self, populated_store: MemoryStore) -> None:
        """get_dashboard should count fraud/dispute tickets."""
        agent = InsightAgent(populated_store)
        result = agent.get_dashboard()
        # populated_store has 2 FRAUD_DISPUTE
        assert result.data.fraud_count == 2

    def test_get_dashboard_counts_resolved(self, populated_store: MemoryStore) -> None:
        """get_dashboard should count resolved tickets."""
        agent = InsightAgent(populated_store)
        result = agent.get_dashboard()
        # populated_store has 1 RESOLVED
        assert result.data.resolved_count == 1

    def test_get_dashboard_empty_store(self, memory_store: MemoryStore) -> None:
        """get_dashboard should return zeros for empty store."""
        agent = InsightAgent(memory_store)
        result = agent.get_dashboard()
        assert result.data.open_count == 0
        assert result.data.high_priority_count == 0
        assert result.data.fraud_count == 0
        assert result.data.resolved_count == 0


class TestInsightAgentGetSummary:
    """Tests for InsightAgent.get_summary()."""

    def test_get_summary_returns_string(self, populated_store: MemoryStore) -> None:
        """get_summary should return a summary string."""
        agent = InsightAgent(populated_store)
        result = agent.get_summary()
        assert result.success is True
        assert isinstance(result.data, str)

    def test_get_summary_includes_total(self, populated_store: MemoryStore) -> None:
        """get_summary should include total ticket count."""
        agent = InsightAgent(populated_store)
        result = agent.get_summary()
        assert "Total tickets:" in result.data


class TestInsightAgentGetCategoryBreakdown:
    """Tests for InsightAgent.get_category_breakdown()."""

    def test_get_category_breakdown_returns_dict(self, populated_store: MemoryStore) -> None:
        """get_category_breakdown should return dict."""
        agent = InsightAgent(populated_store)
        result = agent.get_category_breakdown()
        assert result.success is True
        assert isinstance(result.data, dict)

    def test_get_category_breakdown_counts_categories(self, populated_store: MemoryStore) -> None:
        """get_category_breakdown should count each category."""
        agent = InsightAgent(populated_store)
        result = agent.get_category_breakdown()
        # Check that fraud count is included
        assert "Fraud / Dispute 🚨" in result.data
        assert result.data["Fraud / Dispute 🚨"] == 2


class TestInsightAgentGetPriorityBreakdown:
    """Tests for InsightAgent.get_priority_breakdown()."""

    def test_get_priority_breakdown_returns_dict(self, populated_store: MemoryStore) -> None:
        """get_priority_breakdown should return dict."""
        agent = InsightAgent(populated_store)
        result = agent.get_priority_breakdown()
        assert result.success is True
        assert isinstance(result.data, dict)

    def test_get_priority_breakdown_counts_priorities(self, populated_store: MemoryStore) -> None:
        """get_priority_breakdown should count each priority."""
        agent = InsightAgent(populated_store)
        result = agent.get_priority_breakdown()
        assert "High 🔴" in result.data
        assert result.data["High 🔴"] == 2
