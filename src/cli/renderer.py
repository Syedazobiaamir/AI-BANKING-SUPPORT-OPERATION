"""Output rendering with Rich - tables, colors, emoji indicators."""

from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.models.ticket import DashboardMetrics, Ticket

console = Console()


def render_success(message: str) -> None:
    """Display success message with green checkmark."""
    console.print(f"✅ {message}", style="green")


def render_error(message: str) -> None:
    """Display error message with red X."""
    console.print(f"❌ {message}", style="red")


def render_warning(message: str) -> None:
    """Display warning message with yellow indicator."""
    console.print(f"⚠️  {message}", style="yellow")


def render_info(message: str) -> None:
    """Display informational message."""
    console.print(f"📋 {message}", style="blue")


def render_ticket_table(tickets: list[Ticket], title: str = "Support Tickets") -> None:
    """Display tickets in a formatted table with emoji indicators."""
    if not tickets:
        render_empty_list()
        return

    table = Table(title=f"📋 {title} ({len(tickets)} total)")
    table.add_column("ID", style="cyan", no_wrap=True)
    table.add_column("Title", style="white", max_width=30)
    table.add_column("Category", style="white")
    table.add_column("Priority", style="white")
    table.add_column("Status", style="white")
    table.add_column("Follow-up", style="white")

    for ticket in tickets:
        follow_up = (
            ticket.follow_up_date.isoformat() if ticket.follow_up_date else "—"
        )
        table.add_row(
            ticket.ticket_id,
            ticket.title[:30] + "..." if len(ticket.title) > 30 else ticket.title,
            ticket.category.display,
            ticket.priority.display,
            ticket.status.display,
            follow_up,
        )

    console.print(table)


def render_empty_list() -> None:
    """Display friendly message when no tickets exist."""
    console.print(
        "\n📭 No tickets found.\n"
        "   Use [cyan]bankassist create[/cyan] to create your first ticket!\n",
        style="dim",
    )


def render_ticket_created(ticket: Ticket) -> None:
    """Display ticket creation confirmation with celebration."""
    panel = Panel(
        f"[bold]{ticket.ticket_id}[/bold]: {ticket.title}\n"
        f"Status: {ticket.status.display}\n"
        f"Category: {ticket.category.display}\n"
        f"Priority: {ticket.priority.display}\n"
        f"Follow-up: {ticket.follow_up_date.isoformat() if ticket.follow_up_date else '—'}",
        title="🎉 Ticket created successfully!",
        border_style="green",
    )
    console.print(panel)


def render_ticket_updated(ticket: Ticket) -> None:
    """Display ticket update confirmation."""
    console.print(f"✅ Ticket [cyan]{ticket.ticket_id}[/cyan] updated successfully!")


def render_ticket_resolved(ticket: Ticket) -> None:
    """Display ticket resolution with celebration."""
    panel = Panel(
        f"[bold]{ticket.ticket_id}[/bold]: {ticket.title}\n"
        f"Status: {ticket.status.display}",
        title="🎉 Ticket resolved!",
        border_style="green",
    )
    console.print(panel)


def render_ticket_deleted(ticket: Ticket) -> None:
    """Display ticket deletion confirmation."""
    console.print(f"✅ Ticket [cyan]{ticket.ticket_id}[/cyan] deleted.")


def render_undo_success(action_type: str, ticket: Ticket) -> None:
    """Display undo confirmation."""
    console.print(
        f"🔄 Undid: [yellow]{action_type}[/yellow] {ticket.ticket_id}\n"
        f"   Ticket \"{ticket.title}\" has been restored."
    )


def render_reminders(
    upcoming: list[Ticket],
    overdue: list[Ticket],
) -> None:
    """Display follow-up reminders in sections."""
    from datetime import date

    console.print("\n📅 [bold]Follow-Up Reminders[/bold]\n")

    if overdue:
        console.print("🔴 [bold red]OVERDUE[/bold red] ({})".format(len(overdue)))
        table = Table(show_header=True)
        table.add_column("ID", style="cyan")
        table.add_column("Title")
        table.add_column("Due")
        table.add_column("Status", style="red")

        today = date.today()
        for ticket in overdue:
            days = (today - ticket.follow_up_date).days
            table.add_row(
                ticket.ticket_id,
                ticket.title[:25] + "..." if len(ticket.title) > 25 else ticket.title,
                ticket.follow_up_date.isoformat(),
                f"🔴 {days} day(s) overdue",
            )
        console.print(table)
        console.print()

    if upcoming:
        console.print("⚠️  [bold yellow]UPCOMING[/bold yellow] ({})".format(len(upcoming)))
        table = Table(show_header=True)
        table.add_column("ID", style="cyan")
        table.add_column("Title")
        table.add_column("Due")
        table.add_column("Status", style="yellow")

        today = date.today()
        for ticket in upcoming:
            days = (ticket.follow_up_date - today).days
            table.add_row(
                ticket.ticket_id,
                ticket.title[:25] + "..." if len(ticket.title) > 25 else ticket.title,
                ticket.follow_up_date.isoformat(),
                f"⚠️  in {days} day(s)",
            )
        console.print(table)
        console.print()

    if not upcoming and not overdue:
        console.print("   No reminders scheduled.\n", style="dim")


def render_dashboard(metrics: DashboardMetrics) -> None:
    """Display operational dashboard with metrics."""
    panel_content = (
        f"\n📋 Total Open Tickets:    [bold]{metrics.open_count}[/bold]\n"
        f"🔴 High Priority:         [bold red]{metrics.high_priority_count}[/bold red]\n"
        f"🚨 Fraud Cases:           [bold yellow]{metrics.fraud_count}[/bold yellow]\n"
        f"✅ Resolved:              [bold green]{metrics.resolved_count}[/bold green]\n"
    )
    panel = Panel(
        panel_content,
        title="📊 BankAssist Operations Dashboard",
        border_style="blue",
    )
    console.print(panel)


def render_welcome() -> None:
    """Display welcome banner."""
    console.print(
        "\n[bold blue]🏦 BankAssist Ops CLI[/bold blue] — "
        "Banking Support Ticket Management\n",
    )
