#!/usr/bin/env python3
"""BankAssist Ops CLI - Interactive Banking Support Ticket Management."""

from datetime import date
from typing import Optional

from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.agents.follow_up import FollowUpAgent
from src.agents.fraud_support import FraudSupportAgent
from src.agents.insight import InsightAgent
from src.agents.ticket_management import TicketManagementAgent
from src.agents.undo_recovery import UndoRecoveryAgent
from src.models.enums import Category, Priority, Status
from src.store.json_store import JsonStore

console = Console()
store = JsonStore("tickets.json")


def show_welcome():
    """Display welcome banner and menu."""
    console.print("\n[bold blue]🏦 BankAssist Ops CLI[/bold blue] — Banking Support Ticket Management\n")
    console.print("Commands:")
    console.print("  [cyan]1[/cyan] or [cyan]create[/cyan]     → Create new ticket")
    console.print("  [cyan]2[/cyan] or [cyan]list[/cyan]       → List all tickets")
    console.print("  [cyan]3[/cyan] or [cyan]filter[/cyan]     → Filter tickets")
    console.print("  [cyan]4[/cyan] or [cyan]update[/cyan]     → Update a ticket")
    console.print("  [cyan]5[/cyan] or [cyan]resolve[/cyan]    → Resolve a ticket")
    console.print("  [cyan]6[/cyan] or [cyan]delete[/cyan]     → Delete a ticket")
    console.print("  [cyan]7[/cyan] or [cyan]undo[/cyan]       → Undo last action")
    console.print("  [cyan]8[/cyan] or [cyan]reminders[/cyan]  → View follow-up reminders")
    console.print("  [cyan]9[/cyan] or [cyan]dashboard[/cyan]  → View dashboard")
    console.print("  [cyan]0[/cyan] or [cyan]exit[/cyan]       → Exit")
    console.print()


def prompt_input(text: str, default: str = "") -> str:
    """Prompt for input with optional default."""
    if default:
        result = console.input(f"{text} [{default}]: ").strip()
        return result if result else default
    return console.input(f"{text}: ").strip()


def prompt_choice(text: str, options: list[str], default: int = 1) -> int:
    """Prompt for numeric choice."""
    for i, opt in enumerate(options, 1):
        console.print(f"  [cyan]{i}[/cyan]. {opt}")
    while True:
        choice = prompt_input(f"{text} (1-{len(options)})", str(default))
        if choice.isdigit() and 1 <= int(choice) <= len(options):
            return int(choice)
        console.print("[red]Invalid choice.[/red]")


def cmd_create():
    """Create a new support ticket."""
    console.print("\n[bold]📝 Create New Ticket[/bold]\n")

    # Get title
    while True:
        title = prompt_input("Title")
        if title:
            break
        console.print("[red]Title cannot be empty.[/red]")

    # Get description
    while True:
        description = prompt_input("Description")
        if description:
            break
        console.print("[red]Description cannot be empty.[/red]")

    # Get category
    console.print("\n📂 Category:")
    categories = ["Account Issue 🏦", "Card Issue 💳", "Fraud / Dispute 🚨", "Service Request 🧾"]
    cat_choice = prompt_choice("Select", categories, 4)
    category = [Category.ACCOUNT_ISSUE, Category.CARD_ISSUE, Category.FRAUD_DISPUTE, Category.SERVICE_REQUEST][cat_choice - 1]

    # Get priority
    console.print("\n🎯 Priority:")
    priorities = ["Low 🟢", "Medium 🟡", "High 🔴"]
    pri_choice = prompt_choice("Select", priorities, 2)
    priority = [Priority.LOW, Priority.MEDIUM, Priority.HIGH][pri_choice - 1]

    # Get follow-up date
    follow_up_date = None
    date_str = prompt_input("\n📅 Follow-up date (YYYY-MM-DD, Enter to skip)", "")
    if date_str:
        try:
            follow_up_date = date.fromisoformat(date_str)
        except ValueError:
            console.print("[yellow]Invalid date format. Skipping.[/yellow]")

    # Create ticket
    ticket_agent = TicketManagementAgent(store)
    fraud_agent = FraudSupportAgent()
    undo_agent = UndoRecoveryAgent(store)

    result = ticket_agent.create(
        title=title,
        description=description,
        category=category,
        priority=priority,
        follow_up_date=follow_up_date,
    )

    ticket = result.data

    # Check for fraud escalation
    if fraud_agent.should_escalate(ticket) and ticket.priority != Priority.HIGH:
        ticket = fraud_agent.escalate_to_high_priority(ticket)
        store.save_ticket(ticket)
        console.print("[yellow]⚠️  Fraud/Dispute ticket auto-escalated to HIGH priority.[/yellow]")

    # Record for undo
    undo_agent.push("create", ticket)

    # Show success
    panel = Panel(
        f"[bold]{ticket.ticket_id}[/bold]: {ticket.title}\n"
        f"Category: {ticket.category.display}\n"
        f"Priority: {ticket.priority.display}\n"
        f"Status: {ticket.status.display}\n"
        f"Follow-up: {ticket.follow_up_date.isoformat() if ticket.follow_up_date else '—'}",
        title="🎉 Ticket Created!",
        border_style="green",
    )
    console.print(panel)


def cmd_list():
    """List all tickets."""
    console.print("\n[bold]📋 All Tickets[/bold]\n")

    ticket_agent = TicketManagementAgent(store)
    result = ticket_agent.list()
    tickets = result.data

    if not tickets:
        console.print("[dim]No tickets found. Use 'create' to add one.[/dim]\n")
        return

    table = Table(title=f"📋 Support Tickets ({len(tickets)} total)")
    table.add_column("ID", style="cyan")
    table.add_column("Title", max_width=30)
    table.add_column("Category")
    table.add_column("Priority")
    table.add_column("Status")
    table.add_column("Follow-up")

    for t in tickets:
        table.add_row(
            t.ticket_id,
            t.title[:30] + "..." if len(t.title) > 30 else t.title,
            t.category.display,
            t.priority.display,
            t.status.display,
            t.follow_up_date.isoformat() if t.follow_up_date else "—",
        )

    console.print(table)
    console.print()


def cmd_filter():
    """Filter tickets."""
    console.print("\n[bold]🔍 Filter Tickets[/bold]\n")

    # Status filter
    console.print("Filter by status:")
    statuses = ["Open ⏳", "In Progress 🔄", "Resolved ✅", "Skip (no filter)"]
    status_choice = prompt_choice("Select", statuses, 4)
    status_filter = [Status.OPEN, Status.IN_PROGRESS, Status.RESOLVED, None][status_choice - 1]

    # Priority filter
    console.print("\nFilter by priority:")
    priorities = ["Low 🟢", "Medium 🟡", "High 🔴", "Skip (no filter)"]
    pri_choice = prompt_choice("Select", priorities, 4)
    priority_filter = [Priority.LOW, Priority.MEDIUM, Priority.HIGH, None][pri_choice - 1]

    ticket_agent = TicketManagementAgent(store)
    result = ticket_agent.filter(status=status_filter, priority=priority_filter)
    tickets = result.data

    if not tickets:
        console.print("\n[dim]No tickets match the filter.[/dim]\n")
        return

    table = Table(title=f"🔍 Filtered Tickets ({len(tickets)} found)")
    table.add_column("ID", style="cyan")
    table.add_column("Title", max_width=30)
    table.add_column("Category")
    table.add_column("Priority")
    table.add_column("Status")

    for t in tickets:
        table.add_row(
            t.ticket_id,
            t.title[:30],
            t.category.display,
            t.priority.display,
            t.status.display,
        )

    console.print(table)
    console.print()


def cmd_update():
    """Update a ticket."""
    console.print("\n[bold]✏️ Update Ticket[/bold]\n")

    ticket_id = prompt_input("Enter Ticket ID (e.g., TKT-001)")
    if not ticket_id:
        return

    ticket_agent = TicketManagementAgent(store)
    undo_agent = UndoRecoveryAgent(store)

    result = ticket_agent.get(ticket_id.upper())
    if not result.success:
        console.print(f"[red]❌ {result.message}[/red]\n")
        return

    ticket = result.data
    console.print(f"\nUpdating: [cyan]{ticket.ticket_id}[/cyan] - {ticket.title}")
    console.print("[dim](Press Enter to skip any field)[/dim]\n")

    # Record for undo
    undo_agent.push("update", ticket)

    # Get updates
    new_title = prompt_input(f"New title", "")
    new_desc = prompt_input(f"New description", "")

    console.print("\nNew priority (Enter to skip):")
    priorities = ["Low 🟢", "Medium 🟡", "High 🔴", "Skip"]
    pri_choice = prompt_choice("Select", priorities, 4)
    new_priority = [Priority.LOW, Priority.MEDIUM, Priority.HIGH, None][pri_choice - 1]

    result = ticket_agent.update(
        ticket_id=ticket_id.upper(),
        title=new_title if new_title else None,
        description=new_desc if new_desc else None,
        priority=new_priority,
    )

    if result.success:
        console.print(f"\n[green]✅ Ticket {ticket_id.upper()} updated![/green]\n")
    else:
        console.print(f"\n[red]❌ {result.message}[/red]\n")


def cmd_resolve():
    """Resolve a ticket."""
    console.print("\n[bold]✅ Resolve Ticket[/bold]\n")

    ticket_id = prompt_input("Enter Ticket ID (e.g., TKT-001)")
    if not ticket_id:
        return

    ticket_agent = TicketManagementAgent(store)
    undo_agent = UndoRecoveryAgent(store)

    get_result = ticket_agent.get(ticket_id.upper())
    if not get_result.success:
        console.print(f"[red]❌ {get_result.message}[/red]\n")
        return

    # Record for undo
    undo_agent.push("resolve", get_result.data)

    result = ticket_agent.resolve(ticket_id.upper())

    if result.success:
        panel = Panel(
            f"[bold]{result.data.ticket_id}[/bold]: {result.data.title}\n"
            f"Status: {result.data.status.display}",
            title="🎉 Ticket Resolved!",
            border_style="green",
        )
        console.print(panel)
    else:
        console.print(f"[red]❌ {result.message}[/red]\n")


def cmd_delete():
    """Delete a ticket."""
    console.print("\n[bold]🗑️ Delete Ticket[/bold]\n")

    ticket_id = prompt_input("Enter Ticket ID (e.g., TKT-001)")
    if not ticket_id:
        return

    ticket_agent = TicketManagementAgent(store)
    fraud_agent = FraudSupportAgent()
    undo_agent = UndoRecoveryAgent(store)

    result = ticket_agent.get(ticket_id.upper())
    if not result.success:
        console.print(f"[red]❌ {result.message}[/red]\n")
        return

    ticket = result.data

    # Fraud warning
    warning = fraud_agent.get_delete_warning(ticket)
    if warning:
        console.print(f"[yellow]⚠️  {warning}[/yellow]")

    # Confirm
    confirm = prompt_input(f"Delete '{ticket.title}'? (yes/no)", "no")
    if confirm.lower() not in ["yes", "y"]:
        console.print("[dim]Deletion cancelled.[/dim]\n")
        return

    # Record for undo
    undo_agent.push("delete", ticket)

    result = ticket_agent.delete(ticket_id.upper())
    if result.success:
        console.print(f"[green]✅ Ticket {ticket_id.upper()} deleted.[/green]\n")
    else:
        console.print(f"[red]❌ {result.message}[/red]\n")


def cmd_undo():
    """Undo last action."""
    console.print("\n[bold]🔄 Undo Last Action[/bold]\n")

    undo_agent = UndoRecoveryAgent(store)

    if not undo_agent.can_undo():
        console.print("[yellow]No actions to undo.[/yellow]\n")
        return

    last_action = undo_agent.peek_last_action()
    console.print(f"Undoing: {last_action.action_type} on {last_action.ticket_snapshot.ticket_id}")

    result = undo_agent.pop()

    if result.success:
        console.print(f"[green]🔄 Undone! Ticket '{result.data.title}' restored.[/green]\n")
    else:
        console.print(f"[red]❌ {result.message}[/red]\n")


def cmd_reminders():
    """View follow-up reminders."""
    console.print("\n[bold]📅 Follow-Up Reminders[/bold]\n")

    follow_up_agent = FollowUpAgent(store)

    overdue = follow_up_agent.get_overdue().data
    upcoming = follow_up_agent.get_upcoming(days_ahead=7).data

    if overdue:
        console.print("[bold red]🔴 OVERDUE[/bold red]")
        for t in overdue:
            days = (date.today() - t.follow_up_date).days
            console.print(f"  {t.ticket_id}: {t.title} ({days} day(s) overdue)")
        console.print()

    if upcoming:
        console.print("[bold yellow]⚠️ UPCOMING (next 7 days)[/bold yellow]")
        for t in upcoming:
            days = (t.follow_up_date - date.today()).days
            console.print(f"  {t.ticket_id}: {t.title} (in {days} day(s))")
        console.print()

    if not overdue and not upcoming:
        console.print("[dim]No reminders scheduled.[/dim]\n")


def cmd_dashboard():
    """View dashboard."""
    insight_agent = InsightAgent(store)
    result = insight_agent.get_dashboard()
    metrics = result.data

    panel = Panel(
        f"\n📋 Total Open Tickets:    [bold]{metrics.open_count}[/bold]\n"
        f"🔴 High Priority:         [bold red]{metrics.high_priority_count}[/bold red]\n"
        f"🚨 Fraud Cases:           [bold yellow]{metrics.fraud_count}[/bold yellow]\n"
        f"✅ Resolved:              [bold green]{metrics.resolved_count}[/bold green]\n",
        title="📊 BankAssist Operations Dashboard",
        border_style="blue",
    )
    console.print(panel)


def main():
    """Main interactive loop."""
    show_welcome()

    commands = {
        "1": cmd_create, "create": cmd_create,
        "2": cmd_list, "list": cmd_list,
        "3": cmd_filter, "filter": cmd_filter,
        "4": cmd_update, "update": cmd_update,
        "5": cmd_resolve, "resolve": cmd_resolve,
        "6": cmd_delete, "delete": cmd_delete,
        "7": cmd_undo, "undo": cmd_undo,
        "8": cmd_reminders, "reminders": cmd_reminders,
        "9": cmd_dashboard, "dashboard": cmd_dashboard,
    }

    while True:
        try:
            cmd = console.input("[bold blue]bankassist>[/bold blue] ").strip().lower()

            if cmd in ["0", "exit", "quit", "q"]:
                console.print("\n[dim]Goodbye! 👋[/dim]\n")
                break
            elif cmd in ["help", "?"]:
                show_welcome()
            elif cmd in commands:
                commands[cmd]()
            elif cmd == "":
                continue
            else:
                console.print(f"[red]Unknown command: {cmd}. Type 'help' for options.[/red]")

        except KeyboardInterrupt:
            console.print("\n[dim]Goodbye! 👋[/dim]\n")
            break
        except EOFError:
            break


if __name__ == "__main__":
    main()
