# Research: BankAssist Ops CLI — Phase I

**Feature**: 001-support-ticket-cli
**Date**: 2026-01-10
**Purpose**: Resolve technology decisions and document rationale

## Decision 1: CLI Framework — Typer vs Click

### Decision: **Typer**

### Rationale

Typer builds on Click but provides:
- Type hints for automatic argument parsing
- Built-in `--help` generation from docstrings
- Modern Python 3.10+ syntax alignment
- Better guided prompts via `typer.prompt()` with validation
- Rich integration out of the box

### Alternatives Considered

| Option | Pros | Cons |
|--------|------|------|
| Click | Mature, well-documented | Verbose decorators, no type hints |
| argparse | Standard library | Manual everything, poor UX |
| Fire | Zero config | Limited customization |

### Implementation Impact

```python
# Typer example for guided prompts
import typer
from typing import Optional

app = typer.Typer()

@app.command()
def create(
    title: str = typer.Option(..., prompt="📝 Ticket title"),
    category: str = typer.Option(..., prompt="📂 Category")
):
    ...
```

---

## Decision 2: Terminal Formatting — Rich vs Colorama

### Decision: **Rich**

### Rationale

Rich provides:
- Built-in table rendering with Unicode alignment
- Emoji support across platforms (with fallbacks)
- Color themes and markup syntax
- Progress bars and panels for future enhancements
- Active maintenance and Typer integration

### Alternatives Considered

| Option | Pros | Cons |
|--------|------|------|
| Colorama | Simple, Windows support | No tables, manual formatting |
| Tabulate | Good tables | No colors, no emoji handling |
| Blessed | Full TUI | Overkill for CLI |

### Implementation Impact

```python
from rich.console import Console
from rich.table import Table

console = Console()

def render_ticket_table(tickets: list[Ticket]) -> None:
    table = Table(title="📋 Support Tickets")
    table.add_column("ID", style="cyan")
    table.add_column("Title")
    table.add_column("Status")
    # ...
    console.print(table)
```

---

## Decision 3: Data Modeling — Dataclasses vs Pydantic

### Decision: **Dataclasses** (stdlib)

### Rationale

For Phase I (in-memory, no persistence):
- No serialization/validation complexity needed
- Zero dependencies
- Python 3.10+ dataclasses support `slots=True` for memory efficiency
- Constitution requires minimal dependencies

Pydantic would be appropriate for Phase II (REST API validation).

### Alternatives Considered

| Option | Pros | Cons |
|--------|------|------|
| Pydantic | Validation, serialization | Overkill for Phase I |
| attrs | Fast, slots default | Extra dependency |
| NamedTuple | Immutable | No default values |

### Implementation Impact

```python
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass(slots=True)
class Ticket:
    ticket_id: str
    title: str
    description: str
    category: Category
    priority: Priority
    status: Status = Status.OPEN
    follow_up_date: Optional[datetime] = None
    created_at: datetime = field(default_factory=datetime.now)
```

---

## Decision 4: Testing Framework — pytest

### Decision: **pytest** with pytest-mock

### Rationale

- Industry standard for Python testing
- Fixtures for Subagent dependency injection
- Parametrize for testing multiple ticket scenarios
- pytest-mock for isolating Subagent unit tests

### Implementation Impact

```python
# tests/conftest.py
import pytest
from src.store.memory_store import MemoryStore

@pytest.fixture
def store():
    return MemoryStore()

@pytest.fixture
def ticket_agent(store):
    return TicketManagementAgent(store)
```

---

## Decision 5: Enum Implementation — Standard Enum

### Decision: **enum.Enum** with emoji display

### Rationale

Use stdlib Enum with a `display` property for emoji rendering:
- Type safety for category, priority, status
- Single source of truth for valid values
- Clean separation of internal value and display format

### Implementation Impact

```python
from enum import Enum

class Category(Enum):
    ACCOUNT_ISSUE = "account_issue"
    CARD_ISSUE = "card_issue"
    FRAUD_DISPUTE = "fraud_dispute"
    SERVICE_REQUEST = "service_request"

    @property
    def display(self) -> str:
        return {
            self.ACCOUNT_ISSUE: "Account Issue 🏦",
            self.CARD_ISSUE: "Card Issue 💳",
            self.FRAUD_DISPUTE: "Fraud / Dispute 🚨",
            self.SERVICE_REQUEST: "Service Request 🧾",
        }[self]
```

---

## Decision 6: Undo Implementation — Command Pattern with Stack

### Decision: **Stack-based snapshots**

### Rationale

For Phase I simplicity:
- Store full ticket snapshots before mutations
- Stack with max depth (100 entries)
- Restore by replacing current state with snapshot

More sophisticated event sourcing would be Phase IV/V.

### Implementation Impact

```python
@dataclass
class ActionEntry:
    action_type: str  # "create", "update", "delete", "resolve"
    ticket_snapshot: Ticket  # State before action
    timestamp: datetime
```

---

## Resolved Clarifications

| Item | Resolution |
|------|------------|
| CLI framework | Typer (modern, type-hint based) |
| Terminal output | Rich (tables, colors, emoji) |
| Data models | Dataclasses (stdlib, minimal deps) |
| Testing | pytest + pytest-mock |
| Enums | stdlib Enum with display property |
| Undo mechanism | Stack-based full snapshots |

---

## Dependencies Summary

```toml
# pyproject.toml (Phase I)
[project]
name = "bankassist-cli"
version = "0.1.0"
requires-python = ">=3.10"
dependencies = [
    "typer>=0.9.0",
    "rich>=13.0.0",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0.0",
    "pytest-mock>=3.10.0",
]
```
