# Subagent API Contracts: BankAssist Ops CLI — Phase I

**Feature**: 001-support-ticket-cli
**Date**: 2026-01-10
**Purpose**: Define internal API contracts for all Subagents

## Common Types

### AgentResult

All Subagent methods return this structured result:

```python
@dataclass
class AgentResult:
    success: bool           # True if operation completed successfully
    data: Any               # Payload (Ticket, list[Ticket], DashboardMetrics, etc.)
    message: str            # Human-readable message for CLI renderer
    warning: Optional[str]  # Optional warning (e.g., fraud delete warning)
```

**Contract Rules**:
- `success=True`: Operation completed, `data` contains result
- `success=False`: Operation failed, `message` explains why, `data` may be None
- `warning`: Non-blocking alert (e.g., "This is a fraud case")

---

## TicketManagementAgent

**Responsibility**: Core CRUD operations for tickets

### create(title, description, category, priority, follow_up_date?) → AgentResult

Creates a new ticket.

**Inputs**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| title | str | Yes | Ticket title (non-empty) |
| description | str | Yes | Ticket description (non-empty) |
| category | Category | Yes | Ticket category enum |
| priority | Priority | Yes | Ticket priority enum |
| follow_up_date | Optional[date] | No | Follow-up reminder date |

**Outputs**:
- `success=True`: `data` = created Ticket object
- `success=False`: `message` = validation error

**Side Effects**:
- Pushes ActionEntry to undo history
- Increments ID counter

**Example**:
```python
result = agent.create(
    title="Card blocked after travel",
    description="Customer card declined in Europe",
    category=Category.CARD_ISSUE,
    priority=Priority.MEDIUM
)
# result.data = Ticket(ticket_id="TKT-001", ...)
```

---

### update(ticket_id, updates) → AgentResult

Updates an existing ticket's mutable fields.

**Inputs**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| ticket_id | str | Yes | Ticket ID to update |
| updates | dict | Yes | Fields to update (description, category, priority, follow_up_date) |

**Outputs**:
- `success=True`: `data` = updated Ticket object
- `success=False`: `message` = "Ticket not found" or validation error

**Side Effects**:
- Pushes ActionEntry (with pre-update snapshot) to undo history

---

### resolve(ticket_id) → AgentResult

Marks a ticket as resolved.

**Inputs**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| ticket_id | str | Yes | Ticket ID to resolve |

**Outputs**:
- `success=True`: `data` = resolved Ticket object
- `success=False`: `message` = "Ticket not found" or "Already resolved"

**Side Effects**:
- Pushes ActionEntry (with pre-resolve snapshot) to undo history

---

### delete(ticket_id) → AgentResult

Deletes a ticket permanently.

**Inputs**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| ticket_id | str | Yes | Ticket ID to delete |

**Outputs**:
- `success=True`: `data` = deleted Ticket object (for confirmation display)
- `success=False`: `message` = "Ticket not found"

**Side Effects**:
- Pushes ActionEntry (with pre-delete snapshot) to undo history
- Removes ticket from store

---

### get(ticket_id) → AgentResult

Retrieves a single ticket by ID.

**Inputs**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| ticket_id | str | Yes | Ticket ID to retrieve |

**Outputs**:
- `success=True`: `data` = Ticket object
- `success=False`: `message` = "Ticket not found"

---

### list() → AgentResult

Retrieves all tickets.

**Outputs**:
- `success=True`: `data` = list[Ticket] (sorted by created_at descending)
- Always succeeds (empty list if no tickets)

---

### filter(status?, category?, priority?) → AgentResult

Filters tickets by criteria.

**Inputs**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| status | Optional[Status] | No | Filter by status |
| category | Optional[Category] | No | Filter by category |
| priority | Optional[Priority] | No | Filter by priority |

**Outputs**:
- `success=True`: `data` = list[Ticket] matching all provided criteria

---

## FraudSupportAgent

**Responsibility**: Fraud-specific business rules

### should_escalate(category) → bool

Determines if a ticket category requires automatic priority escalation.

**Inputs**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| category | Category | Yes | Ticket category |

**Outputs**:
- `True` if category == FRAUD_DISPUTE
- `False` otherwise

**Usage**: Called during ticket creation to auto-set High priority

---

### get_delete_warning(ticket) → Optional[str]

Returns a warning message if deleting a fraud ticket.

**Inputs**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| ticket | Ticket | Yes | Ticket to check |

**Outputs**:
- Warning string if ticket.category == FRAUD_DISPUTE
- None otherwise

**Example**:
```python
warning = fraud_agent.get_delete_warning(ticket)
# warning = "⚠️ This is a Fraud / Dispute case. Deletion will remove all case history."
```

---

## FollowUpAgent

**Responsibility**: Follow-up date management and reminders

### set_follow_up(ticket_id, date) → AgentResult

Sets or updates a ticket's follow-up date.

**Inputs**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| ticket_id | str | Yes | Ticket ID |
| date | date | Yes | Follow-up date (must be valid ISO 8601) |

**Outputs**:
- `success=True`: `data` = updated Ticket
- `success=False`: `message` = validation error or ticket not found

---

### clear_follow_up(ticket_id) → AgentResult

Removes a ticket's follow-up date.

**Inputs**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| ticket_id | str | Yes | Ticket ID |

**Outputs**:
- `success=True`: `data` = updated Ticket
- `success=False`: `message` = ticket not found

---

### get_upcoming() → AgentResult

Returns tickets with follow-up dates in the future.

**Outputs**:
- `success=True`: `data` = list[Ticket] sorted by follow_up_date ascending

---

### get_overdue() → AgentResult

Returns tickets with follow-up dates in the past.

**Outputs**:
- `success=True`: `data` = list[Ticket] sorted by follow_up_date ascending (most overdue first)

---

## InsightAgent

**Responsibility**: Dashboard metrics calculation

### get_dashboard() → AgentResult

Calculates operational metrics from current ticket state.

**Outputs**:
- `success=True`: `data` = DashboardMetrics

**Calculation**:
```python
DashboardMetrics(
    open_count=len([t for t in tickets if t.status in (OPEN, IN_PROGRESS)]),
    high_priority_count=len([t for t in tickets if t.priority == HIGH]),
    fraud_count=len([t for t in tickets if t.category == FRAUD_DISPUTE]),
    resolved_count=len([t for t in tickets if t.status == RESOLVED])
)
```

---

## UndoRecoveryAgent

**Responsibility**: Action history and state restoration

### push(action_type, ticket) → None

Records an action for potential undo.

**Inputs**:
| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| action_type | str | Yes | "create", "update", "delete", "resolve" |
| ticket | Ticket | Yes | Ticket snapshot before the action |

**Side Effects**:
- Adds ActionEntry to history stack
- Drops oldest entry if stack exceeds 100

---

### pop() → AgentResult

Undoes the last action.

**Outputs**:
- `success=True`: `data` = restored Ticket, `message` describes what was undone
- `success=False`: `message` = "Nothing to undo"

**Undo Logic by Action Type**:
| Action | Undo Behavior |
|--------|---------------|
| create | Delete the created ticket |
| update | Restore ticket to pre-update snapshot |
| delete | Restore deleted ticket |
| resolve | Restore ticket to pre-resolve status |

---

### can_undo() → bool

Checks if undo is available.

**Outputs**:
- `True` if history stack is not empty
- `False` otherwise

---

### get_history_depth() → int

Returns number of undoable actions.

**Outputs**:
- Integer count of actions in history stack (max 100)

---

## Error Handling Contract

All Subagents MUST:
1. Never raise exceptions to CLI layer — return `AgentResult(success=False, message="...")` instead
2. Never print directly to console — return messages for CLI renderer
3. Validate inputs before mutating state
4. Include actionable guidance in error messages

**Error Message Format**:
```
"Ticket TKT-001 not found. Use 'list' to see available tickets."
"Title cannot be empty. Please provide a ticket title."
"Invalid date format. Use YYYY-MM-DD (e.g., 2026-01-15)."
```
