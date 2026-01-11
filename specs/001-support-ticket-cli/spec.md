# Feature Specification: BankAssist Ops CLI — Phase I Support Ticket Management

**Feature Branch**: `001-support-ticket-cli`
**Created**: 2026-01-10
**Status**: Draft
**Input**: User description: "BankAssist Ops CLI Phase I Specifications - Banking support ticket management with Subagent architecture"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Create Support Ticket (Priority: P1)

As a customer support agent, I want to create a new support ticket through guided prompts so that I can quickly log a customer's banking issue with all required details.

**Why this priority**: Creating tickets is the foundational operation — without it, no other ticket operations are possible. This enables the core value proposition of the CLI.

**Independent Test**: Can be fully tested by running the create ticket command, answering guided prompts, and verifying a ticket is created with correct details and confirmation message.

**Acceptance Scenarios**:

1. **Given** the CLI is running and no tickets exist, **When** the user initiates create ticket and provides title, description, category, and priority, **Then** a new ticket is created with auto-generated ID, Open status, current timestamp, and a confirmation message with 🎉 emoji is displayed.

2. **Given** the CLI is running, **When** the user initiates create ticket but provides an empty title, **Then** the system displays a friendly error message (❌) and re-prompts for a valid title.

3. **Given** the CLI is running, **When** the user initiates create ticket and selects "Fraud / Dispute 🚨" category, **Then** the ticket is automatically assigned High priority and confirmation indicates escalation.

---

### User Story 2 - View and Filter Tickets (Priority: P2)

As a customer support agent, I want to view all tickets in a formatted table and filter by status, category, or priority so that I can quickly find the cases I need to work on.

**Why this priority**: After creating tickets, agents need to view and navigate them efficiently. This enables workflow management and case prioritization.

**Independent Test**: Can be tested by creating sample tickets, then using view commands with various filters and verifying correct table output with emoji indicators.

**Acceptance Scenarios**:

1. **Given** multiple tickets exist with different statuses, **When** the user requests to view all tickets, **Then** an emoji-enhanced table displays all tickets with ID, title, category icon, priority indicator, status emoji, and follow-up date.

2. **Given** tickets exist with various statuses, **When** the user filters by status "Open", **Then** only tickets with Open ⏳ status are displayed in the table.

3. **Given** tickets exist, **When** the user filters by category "Fraud / Dispute", **Then** only tickets with 🚨 category are displayed.

4. **Given** no tickets exist, **When** the user requests to view tickets, **Then** a friendly message indicates no tickets found with suggestion to create one.

---

### User Story 3 - Update Ticket Details (Priority: P3)

As a customer support agent, I want to update a ticket's description, category, priority, or follow-up date so that I can keep ticket information accurate as the case evolves.

**Why this priority**: Cases evolve during resolution — agents need to modify tickets to reflect new information without recreating them.

**Independent Test**: Can be tested by creating a ticket, updating one or more fields, and verifying the changes are reflected in ticket view.

**Acceptance Scenarios**:

1. **Given** a ticket exists with ID "TKT-001", **When** the user updates the description, **Then** the ticket's description changes and a confirmation message (✅) is displayed.

2. **Given** a ticket exists, **When** the user updates priority from Low to High, **Then** the priority changes and the ticket appears with 🔴 indicator.

3. **Given** a ticket exists, **When** the user updates with an invalid ticket ID, **Then** a friendly error message (❌) is displayed indicating ticket not found.

---

### User Story 4 - Resolve Ticket (Priority: P4)

As a customer support agent, I want to mark a ticket as resolved so that I can close completed cases and track resolution metrics.

**Why this priority**: Resolution is the natural endpoint of ticket lifecycle — essential for tracking completed work and clearing the queue.

**Independent Test**: Can be tested by creating a ticket, resolving it, and verifying status changes to Resolved ✅.

**Acceptance Scenarios**:

1. **Given** a ticket exists with status Open or In Progress, **When** the user resolves the ticket, **Then** status changes to Resolved ✅ and a celebration confirmation (🎉) is displayed.

2. **Given** a ticket is already Resolved, **When** the user attempts to resolve it again, **Then** a friendly warning (⚠️) indicates ticket is already resolved.

---

### User Story 5 - Delete Ticket with Confirmation (Priority: P5)

As a customer support agent, I want to delete a ticket with explicit confirmation so that I can remove test or erroneous entries while being protected from accidental deletion.

**Why this priority**: Deletion is a destructive operation needed for data hygiene but must be protected. Lower priority because it's less frequent than CRUD operations.

**Independent Test**: Can be tested by creating a ticket, initiating delete, confirming, and verifying ticket no longer appears in list.

**Acceptance Scenarios**:

1. **Given** a ticket exists, **When** the user initiates delete and confirms "yes", **Then** the ticket is removed and confirmation (✅) is displayed.

2. **Given** a ticket exists, **When** the user initiates delete and confirms "no", **Then** the ticket remains and a cancellation message is displayed.

3. **Given** a Fraud / Dispute ticket exists, **When** the user initiates delete, **Then** an additional warning (⚠️) is displayed about deleting fraud-related cases before confirmation.

---

### User Story 6 - Undo Last Action (Priority: P6)

As a customer support agent, I want to undo my last action (create, update, delete, resolve) so that I can recover from mistakes without losing work.

**Why this priority**: Error recovery is important for user confidence but is a safety net rather than primary workflow.

**Independent Test**: Can be tested by performing an action (e.g., delete), then undoing, and verifying the previous state is restored.

**Acceptance Scenarios**:

1. **Given** a ticket was just deleted, **When** the user triggers undo, **Then** the deleted ticket is restored and confirmation (🔄) is displayed.

2. **Given** a ticket was just updated, **When** the user triggers undo, **Then** the ticket reverts to previous values.

3. **Given** no previous action exists (fresh session), **When** the user triggers undo, **Then** a friendly message indicates nothing to undo.

---

### User Story 7 - Follow-Up Reminders (Priority: P7)

As a customer support agent, I want to assign follow-up dates to tickets and view upcoming/overdue reminders so that I don't miss important case deadlines.

**Why this priority**: Follow-ups enhance workflow but are supplementary to core CRUD operations.

**Independent Test**: Can be tested by creating tickets with follow-up dates, then viewing reminders and verifying correct categorization of upcoming vs overdue.

**Acceptance Scenarios**:

1. **Given** a ticket has a follow-up date in the future, **When** the user views reminders, **Then** the ticket appears in "Upcoming" section with ⚠️ indicator.

2. **Given** a ticket has a follow-up date in the past, **When** the user views reminders, **Then** the ticket appears in "Overdue" section with 🔴 indicator.

3. **Given** no tickets have follow-up dates, **When** the user views reminders, **Then** a friendly message indicates no reminders scheduled.

---

### User Story 8 - Banking Summary Dashboard (Priority: P8)

As a customer support agent, I want to view a summary dashboard showing operational metrics so that I can understand workload and priorities at a glance.

**Why this priority**: Dashboard provides operational insights but is read-only and doesn't affect core ticket operations.

**Independent Test**: Can be tested by creating various tickets, then viewing dashboard and verifying counts match actual data.

**Acceptance Scenarios**:

1. **Given** tickets exist with various statuses and categories, **When** the user views the dashboard, **Then** a summary displays: total open tickets, high-priority count (🔴), fraud-related count (🚨), and resolved count (✅).

2. **Given** no tickets exist, **When** the user views the dashboard, **Then** all counts show zero with a friendly message.

---

### User Story 9 - CLI Help System (Priority: P9)

As a user, I want to access help information showing available commands and usage examples so that I can learn to use the CLI effectively.

**Why this priority**: Help is essential for usability but supports rather than enables core functionality.

**Independent Test**: Can be tested by invoking help command and verifying complete command list with examples is displayed.

**Acceptance Scenarios**:

1. **Given** the CLI is running, **When** the user requests help, **Then** a formatted list of all commands with brief descriptions is displayed.

2. **Given** the CLI is running, **When** the user requests help for a specific command, **Then** detailed usage information and examples for that command are displayed.

---

### Edge Cases

- What happens when the user enters a ticket ID that doesn't exist? → Friendly error message with suggestion to view available tickets.
- What happens when the user enters an invalid date format for follow-up? → Validation error with expected format shown.
- What happens when the user tries to update a resolved ticket? → Warning that ticket is closed; offer to reopen first.
- What happens when undo history is exhausted? → Clear message that no more actions can be undone.
- What happens when special characters are entered in ticket title/description? → Accept and display safely (no injection vulnerabilities).
- What happens when the user cancels mid-prompt during guided input? → Graceful exit to main menu without partial ticket creation.

## Requirements *(mandatory)*

### Functional Requirements

**Ticket Management**
- **FR-001**: System MUST generate unique ticket IDs in format "TKT-XXX" (auto-incrementing).
- **FR-002**: System MUST support ticket categories: Account Issue 🏦, Card Issue 💳, Fraud / Dispute 🚨, Service Request 🧾.
- **FR-003**: System MUST support ticket priorities: Low 🟢, Medium 🟡, High 🔴.
- **FR-004**: System MUST support ticket statuses: Open ⏳, In Progress 🔄, Resolved ✅.
- **FR-005**: System MUST auto-assign High priority to Fraud / Dispute tickets.
- **FR-006**: System MUST set default status to Open ⏳ for new tickets.
- **FR-007**: System MUST record created_at timestamp when ticket is created.

**User Interface**
- **FR-008**: System MUST use guided input prompts for ticket creation (step-by-step questions).
- **FR-009**: System MUST display emoji indicators for all statuses, categories, and priorities.
- **FR-010**: System MUST display confirmation message after every state-changing action.
- **FR-011**: System MUST display tickets in formatted tables with aligned columns.
- **FR-012**: System MUST never crash on invalid input — display friendly error messages instead.
- **FR-013**: System MUST use friendly, reassuring language in all messages.

**Filtering and Views**
- **FR-014**: System MUST support filtering tickets by status.
- **FR-015**: System MUST support filtering tickets by category.
- **FR-016**: System MUST support filtering tickets by priority.
- **FR-017**: System MUST support viewing all tickets without filters.

**Follow-Up Management**
- **FR-018**: System MUST support optional follow-up date assignment to tickets.
- **FR-019**: System MUST categorize follow-ups as "Upcoming" (future date) or "Overdue" (past date).
- **FR-020**: System MUST display overdue follow-ups with 🔴 indicator.

**Undo Functionality**
- **FR-021**: System MUST maintain history of actions for undo capability.
- **FR-022**: System MUST support undoing: create, update, delete, resolve operations.
- **FR-023**: System MUST restore exact previous state on undo (not just last field).

**Dashboard**
- **FR-024**: System MUST calculate and display: total open tickets, high-priority count, fraud-related count, resolved count.

**Help System**
- **FR-025**: System MUST provide list of all available commands with descriptions.
- **FR-026**: System MUST provide detailed help for individual commands with usage examples.

**Delete Safety**
- **FR-027**: System MUST require explicit confirmation before deleting any ticket.
- **FR-028**: System MUST display additional warning when deleting Fraud / Dispute tickets.

**Architecture (Constitution Compliance)**
- **FR-029**: All business logic MUST be implemented in Subagents, not in CLI command handlers.
- **FR-030**: CLI MUST only parse commands, invoke Subagents, and render output.
- **FR-031**: Subagents MUST return structured results (success/failure, data, messages) — not print directly.
- **FR-032**: System MUST store all data in-memory only (no persistence).

### Key Entities

- **Support Ticket**: Represents a banking support case. Attributes: ticket_id (auto-generated, format TKT-XXX), title (required string), description (required string), category (enum), priority (enum), status (enum), follow_up_date (optional date), created_at (timestamp).

- **Action History Entry**: Represents a recorded action for undo capability. Attributes: action_type (create/update/delete/resolve), ticket_snapshot (full ticket state before action), timestamp.

- **Dashboard Metrics**: Aggregated counts derived from ticket data. Attributes: open_count, high_priority_count, fraud_count, resolved_count.

### Subagents (Reusable Intelligence Units)

- **TicketManagementAgent**: Creates, updates, resolves, and deletes tickets. Enforces ticket lifecycle rules and validates all inputs.

- **FraudSupportAgent**: Handles Fraud / Dispute category tickets. Enforces automatic High priority escalation. Adds deletion warnings for fraud cases.

- **FollowUpAgent**: Manages follow-up dates. Categorizes reminders as upcoming or overdue. Returns reminder lists sorted by urgency.

- **InsightAgent**: Generates dashboard metrics. Calculates counts across ticket states and categories.

- **UndoRecoveryAgent**: Maintains action history stack. Restores previous ticket states on undo request.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Users can create a complete support ticket in under 60 seconds using guided prompts.
- **SC-002**: Users can find a specific ticket using filters in under 10 seconds.
- **SC-003**: All user actions receive visual confirmation within 1 second.
- **SC-004**: 100% of invalid inputs result in friendly error messages (no crashes or stack traces).
- **SC-005**: Users can successfully undo any of the last 10 actions.
- **SC-006**: Dashboard metrics accurately reflect current ticket state (100% accuracy).
- **SC-007**: All ticket tables display with proper alignment and emoji indicators on standard terminal widths (80+ characters).
- **SC-008**: Users can complete the full ticket lifecycle (create → update → resolve) without consulting external documentation.
- **SC-009**: Fraud / Dispute tickets are automatically escalated to High priority 100% of the time.
- **SC-010**: Follow-up reminders correctly categorize 100% of tickets as upcoming or overdue based on current date.

## Assumptions

- Users have a standard terminal with emoji support (most modern terminals).
- Terminal width is at least 80 characters for proper table display.
- Date format defaults to ISO 8601 (YYYY-MM-DD) for follow-up dates.
- Session state (including undo history) is cleared when CLI exits.
- Ticket IDs start at TKT-001 and increment sequentially within a session.
- "Instant response" means under 100ms for all operations (in-memory only).
