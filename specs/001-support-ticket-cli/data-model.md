# Data Model: BankAssist Ops CLI — Phase I

**Feature**: 001-support-ticket-cli
**Date**: 2026-01-10
**Source**: spec.md Key Entities section

## Entity Relationship Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        MemoryStore                              │
│                                                                 │
│  ┌─────────────────┐    ┌─────────────────┐                    │
│  │ tickets         │    │ history         │                    │
│  │ dict[str,Ticket]│    │ list[ActionEntry]│                   │
│  └────────┬────────┘    └────────┬────────┘                    │
│           │                      │                              │
│           ▼                      ▼                              │
│  ┌─────────────────┐    ┌─────────────────┐                    │
│  │ Ticket          │◄───│ ActionEntry     │                    │
│  │                 │    │                 │                    │
│  │ • ticket_id     │    │ • action_type   │                    │
│  │ • title         │    │ • ticket_snapshot│                   │
│  │ • description   │    │ • timestamp     │                    │
│  │ • category ─────┼────►Category (enum)  │                    │
│  │ • priority ─────┼────►Priority (enum)  │                    │
│  │ • status ───────┼────►Status (enum)    │                    │
│  │ • follow_up_date│    └─────────────────┘                    │
│  │ • created_at    │                                           │
│  └─────────────────┘                                           │
│                                                                 │
│  ┌─────────────────┐                                           │
│  │ DashboardMetrics│  (computed, not stored)                   │
│  │                 │                                           │
│  │ • open_count    │                                           │
│  │ • high_priority │                                           │
│  │ • fraud_count   │                                           │
│  │ • resolved_count│                                           │
│  └─────────────────┘                                           │
└─────────────────────────────────────────────────────────────────┘
```

## Enums

### Category

| Value | Internal Key | Display |
|-------|--------------|---------|
| Account Issue | `account_issue` | Account Issue 🏦 |
| Card Issue | `card_issue` | Card Issue 💳 |
| Fraud / Dispute | `fraud_dispute` | Fraud / Dispute 🚨 |
| Service Request | `service_request` | Service Request 🧾 |

```python
class Category(Enum):
    ACCOUNT_ISSUE = "account_issue"
    CARD_ISSUE = "card_issue"
    FRAUD_DISPUTE = "fraud_dispute"
    SERVICE_REQUEST = "service_request"
```

### Priority

| Value | Internal Key | Display |
|-------|--------------|---------|
| Low | `low` | Low 🟢 |
| Medium | `medium` | Medium 🟡 |
| High | `high` | High 🔴 |

```python
class Priority(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
```

### Status

| Value | Internal Key | Display |
|-------|--------------|---------|
| Open | `open` | Open ⏳ |
| In Progress | `in_progress` | In Progress 🔄 |
| Resolved | `resolved` | Resolved ✅ |

```python
class Status(Enum):
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
```

## Entities

### Ticket

**Purpose**: Represents a banking support case

| Field | Type | Required | Default | Validation |
|-------|------|----------|---------|------------|
| ticket_id | str | Yes | Auto-generated | Format: `TKT-XXX` |
| title | str | Yes | — | Non-empty, max 100 chars |
| description | str | Yes | — | Non-empty, max 1000 chars |
| category | Category | Yes | — | Valid enum value |
| priority | Priority | Yes | — | Valid enum value; auto-High for Fraud |
| status | Status | Yes | `OPEN` | Valid enum value |
| follow_up_date | Optional[date] | No | None | ISO 8601 format |
| created_at | datetime | Yes | `datetime.now()` | Auto-set on creation |

**State Transitions**:
```
        create
           │
           ▼
        ┌──────┐
        │ OPEN │
        └──┬───┘
           │ (manual)
           ▼
    ┌─────────────┐
    │ IN_PROGRESS │
    └──────┬──────┘
           │ resolve
           ▼
      ┌──────────┐
      │ RESOLVED │
      └──────────┘
```

**Business Rules**:
- `ticket_id` is auto-generated as `TKT-001`, `TKT-002`, etc.
- If `category == FRAUD_DISPUTE`, `priority` MUST be set to `HIGH`
- `status` defaults to `OPEN` on creation
- `created_at` is set automatically and immutable

```python
@dataclass(slots=True)
class Ticket:
    ticket_id: str
    title: str
    description: str
    category: Category
    priority: Priority
    status: Status = Status.OPEN
    follow_up_date: Optional[date] = None
    created_at: datetime = field(default_factory=datetime.now)
```

### ActionEntry

**Purpose**: Records an action for undo capability

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| action_type | str | Yes | One of: `create`, `update`, `delete`, `resolve` |
| ticket_snapshot | Ticket | Yes | Full ticket state before the action |
| timestamp | datetime | Yes | When the action occurred |

**Business Rules**:
- History stack has max depth of 100 entries (oldest dropped when exceeded)
- On `create`: snapshot is the newly created ticket (undo = delete it)
- On `update`: snapshot is the ticket before update (undo = restore it)
- On `delete`: snapshot is the ticket before deletion (undo = restore it)
- On `resolve`: snapshot is the ticket before resolve (undo = restore status)

```python
@dataclass(slots=True)
class ActionEntry:
    action_type: str
    ticket_snapshot: Ticket
    timestamp: datetime = field(default_factory=datetime.now)
```

### DashboardMetrics

**Purpose**: Aggregated counts for operational dashboard (computed, not stored)

| Field | Type | Description |
|-------|------|-------------|
| open_count | int | Tickets with status OPEN or IN_PROGRESS |
| high_priority_count | int | Tickets with priority HIGH |
| fraud_count | int | Tickets with category FRAUD_DISPUTE |
| resolved_count | int | Tickets with status RESOLVED |

```python
@dataclass(frozen=True)
class DashboardMetrics:
    open_count: int
    high_priority_count: int
    fraud_count: int
    resolved_count: int
```

## Store Interface

### MemoryStore

```python
class MemoryStore:
    """In-memory storage for Phase I. No persistence."""

    def __init__(self):
        self.tickets: dict[str, Ticket] = {}
        self.history: list[ActionEntry] = []
        self._id_counter: int = 0

    def get_next_id(self) -> str:
        """Generate next ticket ID (TKT-001, TKT-002, ...)"""
        self._id_counter += 1
        return f"TKT-{self._id_counter:03d}"

    def get_ticket(self, ticket_id: str) -> Optional[Ticket]:
        """Retrieve ticket by ID or None if not found"""
        return self.tickets.get(ticket_id)

    def save_ticket(self, ticket: Ticket) -> None:
        """Save or update a ticket"""
        self.tickets[ticket.ticket_id] = ticket

    def delete_ticket(self, ticket_id: str) -> bool:
        """Remove ticket by ID. Returns True if deleted."""
        if ticket_id in self.tickets:
            del self.tickets[ticket_id]
            return True
        return False

    def get_all_tickets(self) -> list[Ticket]:
        """Get all tickets sorted by created_at descending"""
        return sorted(
            self.tickets.values(),
            key=lambda t: t.created_at,
            reverse=True
        )

    def push_history(self, entry: ActionEntry) -> None:
        """Add action to undo stack (max 100 entries)"""
        self.history.append(entry)
        if len(self.history) > 100:
            self.history.pop(0)

    def pop_history(self) -> Optional[ActionEntry]:
        """Remove and return last action from undo stack"""
        return self.history.pop() if self.history else None
```

## Validation Rules Summary

| Rule | Applies To | Enforcement |
|------|------------|-------------|
| Non-empty title | Ticket.title | TicketManagementAgent.create() |
| Non-empty description | Ticket.description | TicketManagementAgent.create() |
| Valid category enum | Ticket.category | Typer prompt choices |
| Valid priority enum | Ticket.priority | Typer prompt choices |
| Fraud → High priority | Ticket | FraudSupportAgent.should_escalate() |
| Valid date format | follow_up_date | FollowUpAgent.set_follow_up() |
| Ticket exists | update/resolve/delete | TicketManagementAgent |
