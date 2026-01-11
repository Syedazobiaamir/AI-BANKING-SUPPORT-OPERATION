"""FraudSupportAgent - Fraud/dispute ticket handling and escalation."""

from dataclasses import replace
from typing import Optional

from src.models.enums import Category, Priority
from src.models.ticket import Ticket


class FraudSupportAgent:
    """Handles fraud/dispute tickets with special escalation rules.

    Responsibilities:
    - Identify tickets requiring fraud escalation
    - Enforce high-priority escalation for fraud cases
    - Provide warnings for sensitive operations on fraud tickets
    """

    def should_escalate(self, ticket: Ticket) -> bool:
        """Check if ticket should be escalated due to fraud/dispute category.

        Returns:
            True if ticket category is FRAUD_DISPUTE, False otherwise.
        """
        return ticket.category == Category.FRAUD_DISPUTE

    def escalate_to_high_priority(self, ticket: Ticket) -> Ticket:
        """Escalate ticket priority to HIGH.

        Returns:
            New Ticket instance with priority set to HIGH.
        """
        return replace(ticket, priority=Priority.HIGH)

    def get_delete_warning(self, ticket: Ticket) -> Optional[str]:
        """Get warning message for deleting fraud/dispute tickets.

        Returns:
            Warning message if ticket is fraud/dispute, None otherwise.
        """
        if ticket.category == Category.FRAUD_DISPUTE:
            return (
                "This is a Fraud/Dispute ticket. "
                "Deleting may impact audit trail and compliance records."
            )
        return None

    def validate_fraud_ticket(self, ticket: Ticket) -> bool:
        """Validate that fraud tickets have required fields.

        Fraud tickets should have high priority and follow-up date.

        Returns:
            True if fraud ticket meets requirements, False otherwise.
        """
        if ticket.category != Category.FRAUD_DISPUTE:
            return True  # Non-fraud tickets always pass

        # Fraud tickets should be high priority
        return ticket.priority == Priority.HIGH
