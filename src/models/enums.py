"""Enums for BankAssist ticket system."""

from enum import Enum


class Category(Enum):
    """Ticket category types."""

    ACCOUNT_ISSUE = "account_issue"
    CARD_ISSUE = "card_issue"
    FRAUD_DISPUTE = "fraud_dispute"
    SERVICE_REQUEST = "service_request"

    @property
    def display(self) -> str:
        """Return human-readable display with emoji."""
        return {
            Category.ACCOUNT_ISSUE: "Account Issue 🏦",
            Category.CARD_ISSUE: "Card Issue 💳",
            Category.FRAUD_DISPUTE: "Fraud / Dispute 🚨",
            Category.SERVICE_REQUEST: "Service Request 🧾",
        }[self]

    @classmethod
    def from_string(cls, value: str) -> "Category":
        """Parse category from user input string."""
        mapping = {
            "account": cls.ACCOUNT_ISSUE,
            "account issue": cls.ACCOUNT_ISSUE,
            "card": cls.CARD_ISSUE,
            "card issue": cls.CARD_ISSUE,
            "fraud": cls.FRAUD_DISPUTE,
            "fraud / dispute": cls.FRAUD_DISPUTE,
            "service": cls.SERVICE_REQUEST,
            "service request": cls.SERVICE_REQUEST,
        }
        return mapping.get(value.lower().strip(), cls.SERVICE_REQUEST)


class Priority(Enum):
    """Ticket priority levels."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

    @property
    def display(self) -> str:
        """Return human-readable display with emoji."""
        return {
            Priority.LOW: "Low 🟢",
            Priority.MEDIUM: "Medium 🟡",
            Priority.HIGH: "High 🔴",
        }[self]

    @classmethod
    def from_string(cls, value: str) -> "Priority":
        """Parse priority from user input string."""
        mapping = {
            "low": cls.LOW,
            "medium": cls.MEDIUM,
            "high": cls.HIGH,
        }
        return mapping.get(value.lower().strip(), cls.MEDIUM)


class Status(Enum):
    """Ticket status states."""

    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"

    @property
    def display(self) -> str:
        """Return human-readable display with emoji."""
        return {
            Status.OPEN: "Open ⏳",
            Status.IN_PROGRESS: "In Progress 🔄",
            Status.RESOLVED: "Resolved ✅",
        }[self]

    @classmethod
    def from_string(cls, value: str) -> "Status":
        """Parse status from user input string."""
        mapping = {
            "open": cls.OPEN,
            "in progress": cls.IN_PROGRESS,
            "in_progress": cls.IN_PROGRESS,
            "resolved": cls.RESOLVED,
        }
        return mapping.get(value.lower().strip(), cls.OPEN)
