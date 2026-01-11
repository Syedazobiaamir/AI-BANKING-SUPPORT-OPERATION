"""Guided input prompts for ticket operations."""

from datetime import date
from typing import Optional

import typer

from src.models.enums import Category, Priority, Status


def prompt_title() -> str:
    """Prompt for ticket title with validation."""
    while True:
        title = typer.prompt("📝 Ticket title")
        if title.strip():
            return title.strip()
        typer.echo("❌ Title cannot be empty. Please provide a ticket title.")


def prompt_description() -> str:
    """Prompt for ticket description with validation."""
    while True:
        description = typer.prompt("📄 Description")
        if description.strip():
            return description.strip()
        typer.echo("❌ Description cannot be empty. Please provide details.")


def prompt_category() -> Category:
    """Prompt for category selection."""
    typer.echo("\n📂 Select category:")
    typer.echo("  1. Account Issue 🏦")
    typer.echo("  2. Card Issue 💳")
    typer.echo("  3. Fraud / Dispute 🚨")
    typer.echo("  4. Service Request 🧾")

    while True:
        choice = typer.prompt("Enter choice (1-4)", default="4")
        mapping = {
            "1": Category.ACCOUNT_ISSUE,
            "2": Category.CARD_ISSUE,
            "3": Category.FRAUD_DISPUTE,
            "4": Category.SERVICE_REQUEST,
        }
        if choice in mapping:
            return mapping[choice]
        typer.echo("❌ Invalid choice. Please enter 1-4.")


def prompt_priority() -> Priority:
    """Prompt for priority selection."""
    typer.echo("\n🎯 Select priority:")
    typer.echo("  1. Low 🟢")
    typer.echo("  2. Medium 🟡")
    typer.echo("  3. High 🔴")

    while True:
        choice = typer.prompt("Enter choice (1-3)", default="2")
        mapping = {
            "1": Priority.LOW,
            "2": Priority.MEDIUM,
            "3": Priority.HIGH,
        }
        if choice in mapping:
            return mapping[choice]
        typer.echo("❌ Invalid choice. Please enter 1-3.")


def prompt_follow_up_date() -> Optional[date]:
    """Prompt for optional follow-up date."""
    date_str = typer.prompt(
        "📅 Follow-up date (YYYY-MM-DD, press Enter to skip)",
        default="",
    )

    if not date_str.strip():
        return None

    try:
        return date.fromisoformat(date_str.strip())
    except ValueError:
        typer.echo("⚠️  Invalid date format. Skipping follow-up date.")
        return None


def prompt_update_title(current: str) -> Optional[str]:
    """Prompt for title update (Enter to skip)."""
    new_value = typer.prompt(
        f"📝 New title (current: {current}, Enter to skip)",
        default="",
    )
    return new_value.strip() if new_value.strip() else None


def prompt_update_description(current: str) -> Optional[str]:
    """Prompt for description update (Enter to skip)."""
    preview = current[:50] + "..." if len(current) > 50 else current
    new_value = typer.prompt(
        f"📄 New description (current: {preview}, Enter to skip)",
        default="",
    )
    return new_value.strip() if new_value.strip() else None


def prompt_update_category(current: Category) -> Optional[Category]:
    """Prompt for category update (Enter to skip)."""
    typer.echo(f"\n📂 Current category: {current.display}")
    typer.echo("  1. Account Issue 🏦")
    typer.echo("  2. Card Issue 💳")
    typer.echo("  3. Fraud / Dispute 🚨")
    typer.echo("  4. Service Request 🧾")
    typer.echo("  (Enter to keep current)")

    choice = typer.prompt("Enter choice (1-4)", default="")
    mapping = {
        "1": Category.ACCOUNT_ISSUE,
        "2": Category.CARD_ISSUE,
        "3": Category.FRAUD_DISPUTE,
        "4": Category.SERVICE_REQUEST,
    }
    return mapping.get(choice)


def prompt_update_priority(current: Priority) -> Optional[Priority]:
    """Prompt for priority update (Enter to skip)."""
    typer.echo(f"\n🎯 Current priority: {current.display}")
    typer.echo("  1. Low 🟢")
    typer.echo("  2. Medium 🟡")
    typer.echo("  3. High 🔴")
    typer.echo("  (Enter to keep current)")

    choice = typer.prompt("Enter choice (1-3)", default="")
    mapping = {
        "1": Priority.LOW,
        "2": Priority.MEDIUM,
        "3": Priority.HIGH,
    }
    return mapping.get(choice)


def prompt_update_follow_up(current: Optional[date]) -> Optional[date]:
    """Prompt for follow-up date update (Enter to skip)."""
    current_str = current.isoformat() if current else "not set"
    date_str = typer.prompt(
        f"📅 New follow-up date (current: {current_str}, Enter to skip)",
        default="",
    )

    if not date_str.strip():
        return None

    try:
        return date.fromisoformat(date_str.strip())
    except ValueError:
        typer.echo("⚠️  Invalid date format. Keeping current value.")
        return None


def prompt_delete_confirmation(ticket_id: str, title: str) -> bool:
    """Prompt for delete confirmation."""
    return typer.confirm(
        f"⚠️  Are you sure you want to delete {ticket_id}: \"{title}\"?",
        default=False,
    )


def prompt_status() -> Optional[Status]:
    """Prompt for status selection (for filtering)."""
    typer.echo("\n📊 Select status to filter:")
    typer.echo("  1. Open ⏳")
    typer.echo("  2. In Progress 🔄")
    typer.echo("  3. Resolved ✅")

    choice = typer.prompt("Enter choice (1-3)", default="")
    mapping = {
        "1": Status.OPEN,
        "2": Status.IN_PROGRESS,
        "3": Status.RESOLVED,
    }
    return mapping.get(choice)
