"""CLI commands for BankAssist Ops.

All commands follow the pattern:
1. Gather input (prompts or args)
2. Call Subagent(s)
3. Render result

NO business logic lives here - only orchestration.
"""

import typer

from src.agents.follow_up import FollowUpAgent
from src.agents.fraud_support import FraudSupportAgent
from src.agents.insight import InsightAgent
from src.agents.ticket_management import TicketManagementAgent
from src.agents.undo_recovery import UndoRecoveryAgent
from src.cli import prompts, renderer
from src.models.enums import Category, Priority, Status
from src.store.memory_store import MemoryStore

# Shared store instance for the CLI session
_store = MemoryStore()


def get_store() -> MemoryStore:
    """Get the shared memory store instance."""
    return _store


def create_command() -> None:
    """Create a new support ticket with guided prompts.

    Walks through title, description, category, priority, and optional
    follow-up date. Automatically escalates fraud tickets to high priority.
    """
    renderer.render_info("Creating a new support ticket...")

    # Gather input through guided prompts
    title = prompts.prompt_title()
    description = prompts.prompt_description()
    category = prompts.prompt_category()
    priority = prompts.prompt_priority()
    follow_up_date = prompts.prompt_follow_up_date()

    # Initialize agents
    ticket_agent = TicketManagementAgent(_store)
    fraud_agent = FraudSupportAgent()
    undo_agent = UndoRecoveryAgent(_store)

    # Create ticket
    result = ticket_agent.create(
        title=title,
        description=description,
        category=category,
        priority=priority,
        follow_up_date=follow_up_date,
    )

    if not result.success:
        renderer.render_error(result.message)
        raise typer.Exit(1)

    ticket = result.data

    # Check for fraud escalation
    if fraud_agent.should_escalate(ticket):
        if ticket.priority != Priority.HIGH:
            ticket = fraud_agent.escalate_to_high_priority(ticket)
            _store.save_ticket(ticket)
            renderer.render_warning(
                "Fraud/Dispute ticket auto-escalated to HIGH priority."
            )

    # Record for undo
    undo_agent.push("create", ticket)

    # Render success
    renderer.render_ticket_created(ticket)


def list_command() -> None:
    """List all support tickets in a formatted table.

    Displays all tickets sorted by creation date (newest first).
    """
    ticket_agent = TicketManagementAgent(_store)
    result = ticket_agent.list()

    if result.success:
        renderer.render_ticket_table(result.data)
    else:
        renderer.render_error(result.message)


def filter_command(
    status: str = typer.Option(None, "--status", "-s", help="Filter by status (open/in-progress/resolved)"),
    category: str = typer.Option(None, "--category", "-c", help="Filter by category"),
    priority: str = typer.Option(None, "--priority", "-p", help="Filter by priority (low/medium/high)"),
) -> None:
    """Filter tickets by status, category, or priority.

    Use options to narrow down the ticket list.
    """
    # Parse status
    status_enum = None
    if status:
        status_map = {
            "open": Status.OPEN,
            "in-progress": Status.IN_PROGRESS,
            "in_progress": Status.IN_PROGRESS,
            "resolved": Status.RESOLVED,
        }
        status_enum = status_map.get(status.lower())
        if status_enum is None:
            renderer.render_error(f"Invalid status: {status}. Use open/in-progress/resolved.")
            raise typer.Exit(1)

    # Parse category
    category_enum = None
    if category:
        category_map = {
            "account": Category.ACCOUNT_ISSUE,
            "account_issue": Category.ACCOUNT_ISSUE,
            "card": Category.CARD_ISSUE,
            "card_issue": Category.CARD_ISSUE,
            "fraud": Category.FRAUD_DISPUTE,
            "fraud_dispute": Category.FRAUD_DISPUTE,
            "service": Category.SERVICE_REQUEST,
            "service_request": Category.SERVICE_REQUEST,
        }
        category_enum = category_map.get(category.lower())
        if category_enum is None:
            renderer.render_error(f"Invalid category: {category}.")
            raise typer.Exit(1)

    # Parse priority
    priority_enum = None
    if priority:
        priority_map = {
            "low": Priority.LOW,
            "medium": Priority.MEDIUM,
            "high": Priority.HIGH,
        }
        priority_enum = priority_map.get(priority.lower())
        if priority_enum is None:
            renderer.render_error(f"Invalid priority: {priority}. Use low/medium/high.")
            raise typer.Exit(1)

    ticket_agent = TicketManagementAgent(_store)
    result = ticket_agent.filter(
        status=status_enum,
        category=category_enum,
        priority=priority_enum,
    )

    if result.success:
        title = "Filtered Tickets"
        filters = []
        if status:
            filters.append(f"status={status}")
        if category:
            filters.append(f"category={category}")
        if priority:
            filters.append(f"priority={priority}")
        if filters:
            title = f"Tickets ({', '.join(filters)})"
        renderer.render_ticket_table(result.data, title=title)
    else:
        renderer.render_error(result.message)


def update_command(
    ticket_id: str = typer.Argument(..., help="Ticket ID to update (e.g., TKT-001)"),
) -> None:
    """Update an existing ticket's details.

    Press Enter to skip any field you don't want to change.
    """
    ticket_agent = TicketManagementAgent(_store)
    undo_agent = UndoRecoveryAgent(_store)

    # First, get the existing ticket
    result = ticket_agent.get(ticket_id)
    if not result.success:
        renderer.render_error(result.message)
        raise typer.Exit(1)

    ticket = result.data
    renderer.render_info(f"Updating ticket {ticket_id}: {ticket.title}")

    # Record original state for undo BEFORE updates
    undo_agent.push("update", ticket)

    # Gather updates through prompts
    new_title = prompts.prompt_update_title(ticket.title)
    new_description = prompts.prompt_update_description(ticket.description)
    new_category = prompts.prompt_update_category(ticket.category)
    new_priority = prompts.prompt_update_priority(ticket.priority)
    new_follow_up = prompts.prompt_update_follow_up(ticket.follow_up_date)

    # Apply updates
    result = ticket_agent.update(
        ticket_id=ticket_id,
        title=new_title,
        description=new_description,
        category=new_category,
        priority=new_priority,
        follow_up_date=new_follow_up,
    )

    if result.success:
        renderer.render_ticket_updated(result.data)
    else:
        renderer.render_error(result.message)
        raise typer.Exit(1)


def resolve_command(
    ticket_id: str = typer.Argument(..., help="Ticket ID to resolve (e.g., TKT-001)"),
) -> None:
    """Mark a ticket as resolved.

    Changes the ticket status to Resolved with a celebration message.
    """
    ticket_agent = TicketManagementAgent(_store)
    undo_agent = UndoRecoveryAgent(_store)

    # Get ticket first for undo
    get_result = ticket_agent.get(ticket_id)
    if not get_result.success:
        renderer.render_error(get_result.message)
        raise typer.Exit(1)

    # Record original state for undo
    undo_agent.push("resolve", get_result.data)

    result = ticket_agent.resolve(ticket_id)

    if result.success:
        if result.warning:
            renderer.render_warning(result.warning)
        renderer.render_ticket_resolved(result.data)
    else:
        renderer.render_error(result.message)
        raise typer.Exit(1)


def delete_command(
    ticket_id: str = typer.Argument(..., help="Ticket ID to delete (e.g., TKT-001)"),
    force: bool = typer.Option(False, "--force", "-f", help="Skip confirmation prompt"),
) -> None:
    """Delete a ticket with confirmation.

    Shows a warning for fraud/dispute tickets before deletion.
    """
    ticket_agent = TicketManagementAgent(_store)
    fraud_agent = FraudSupportAgent()
    undo_agent = UndoRecoveryAgent(_store)

    # First, get the ticket
    result = ticket_agent.get(ticket_id)
    if not result.success:
        renderer.render_error(result.message)
        raise typer.Exit(1)

    ticket = result.data

    # Check for fraud warning
    warning = fraud_agent.get_delete_warning(ticket)
    if warning:
        renderer.render_warning(warning)

    # Confirm deletion
    if not force:
        if not prompts.prompt_delete_confirmation(ticket_id, ticket.title):
            renderer.render_info("Deletion cancelled.")
            raise typer.Exit(0)

    # Record for undo BEFORE delete
    undo_agent.push("delete", ticket)

    # Delete ticket
    result = ticket_agent.delete(ticket_id)
    if result.success:
        renderer.render_ticket_deleted(result.data)
    else:
        renderer.render_error(result.message)
        raise typer.Exit(1)


def undo_command() -> None:
    """Undo the last action (create, update, delete, or resolve).

    Restores the previous state of the affected ticket.
    """
    undo_agent = UndoRecoveryAgent(_store)

    if not undo_agent.can_undo():
        renderer.render_warning("No actions to undo.")
        raise typer.Exit(0)

    # Preview what will be undone
    last_action = undo_agent.peek_last_action()
    if last_action:
        renderer.render_info(
            f"Undoing: {last_action.action_type} on {last_action.ticket_snapshot.ticket_id}"
        )

    result = undo_agent.pop()

    if result.success:
        renderer.render_undo_success(last_action.action_type, result.data)
    else:
        renderer.render_error(result.message)
        raise typer.Exit(1)


def reminders_command() -> None:
    """View follow-up reminders.

    Shows upcoming and overdue follow-up dates with categorization.
    """
    follow_up_agent = FollowUpAgent(_store)

    upcoming_result = follow_up_agent.get_upcoming(days_ahead=7)
    overdue_result = follow_up_agent.get_overdue()

    renderer.render_reminders(
        upcoming=upcoming_result.data,
        overdue=overdue_result.data,
    )


def dashboard_command() -> None:
    """View operational dashboard with metrics.

    Shows counts for open, high-priority, fraud, and resolved tickets.
    """
    insight_agent = InsightAgent(_store)
    result = insight_agent.get_dashboard()

    if result.success:
        renderer.render_dashboard(result.data)
    else:
        renderer.render_error(result.message)
        raise typer.Exit(1)
