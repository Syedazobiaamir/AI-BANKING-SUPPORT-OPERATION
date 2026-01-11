"""BankAssist Ops CLI - Banking Support Ticket Management."""

import typer

from src.cli import commands
from src.cli.renderer import render_welcome

__version__ = "0.1.0"

app = typer.Typer(
    name="bankassist",
    help="🏦 BankAssist Ops CLI — Banking Support Ticket Management",
    add_completion=False,
    rich_markup_mode="rich",
)


def version_callback(value: bool) -> None:
    """Display version and exit."""
    if value:
        typer.echo(f"BankAssist Ops CLI v{__version__}")
        raise typer.Exit()


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    version: bool = typer.Option(
        None,
        "--version",
        "-v",
        callback=version_callback,
        is_eager=True,
        help="Show version and exit.",
    ),
) -> None:
    """🏦 BankAssist Ops CLI — Banking Support Ticket Management.

    A friendly CLI for managing banking support tickets with emoji-enhanced
    output and guided prompts.
    """
    if ctx.invoked_subcommand is None:
        render_welcome()
        raise typer.Exit()


@app.command()
def create() -> None:
    """📝 Create a new support ticket with guided prompts."""
    commands.create_command()


@app.command()
def list() -> None:
    """📋 List all support tickets in a formatted table."""
    commands.list_command()


@app.command()
def filter(
    status: str = typer.Option(
        None, "--status", "-s", help="Filter by status (open/in-progress/resolved)"
    ),
    category: str = typer.Option(
        None, "--category", "-c", help="Filter by category (account/card/fraud/service)"
    ),
    priority: str = typer.Option(
        None, "--priority", "-p", help="Filter by priority (low/medium/high)"
    ),
) -> None:
    """🔍 Filter tickets by status, category, or priority."""
    commands.filter_command(status=status, category=category, priority=priority)


@app.command()
def update(
    ticket_id: str = typer.Argument(..., help="Ticket ID to update (e.g., TKT-001)"),
) -> None:
    """✏️ Update an existing ticket's details."""
    commands.update_command(ticket_id=ticket_id)


@app.command()
def resolve(
    ticket_id: str = typer.Argument(..., help="Ticket ID to resolve (e.g., TKT-001)"),
) -> None:
    """✅ Mark a ticket as resolved."""
    commands.resolve_command(ticket_id=ticket_id)


@app.command()
def delete(
    ticket_id: str = typer.Argument(..., help="Ticket ID to delete (e.g., TKT-001)"),
    force: bool = typer.Option(
        False, "--force", "-f", help="Skip confirmation prompt"
    ),
) -> None:
    """🗑️ Delete a ticket with confirmation."""
    commands.delete_command(ticket_id=ticket_id, force=force)


@app.command()
def undo() -> None:
    """🔄 Undo the last action (create, update, delete, or resolve)."""
    commands.undo_command()


@app.command()
def reminders() -> None:
    """📅 View follow-up reminders (upcoming and overdue)."""
    commands.reminders_command()


@app.command()
def dashboard() -> None:
    """📊 View operational dashboard with metrics."""
    commands.dashboard_command()


if __name__ == "__main__":
    app()
