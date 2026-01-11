# Tasks: BankAssist Ops CLI — Phase I Support Ticket Management

**Input**: Design documents from `/specs/001-support-ticket-cli/`
**Prerequisites**: plan.md ✅, spec.md ✅, research.md ✅, data-model.md ✅, contracts/subagent-api.md ✅

**Tests**: Unit tests for all Subagents are included to verify business logic isolation.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions

- **Single project**: `src/`, `tests/` at repository root (per plan.md)

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [ ] T001 Create project structure with `src/`, `src/cli/`, `src/agents/`, `src/models/`, `src/store/`, `tests/`
- [ ] T002 Initialize Python project with `pyproject.toml` (typer>=0.9.0, rich>=13.0.0, pytest>=7.0.0, pytest-mock>=3.10.0)
- [ ] T003 [P] Create `src/__init__.py`, `src/cli/__init__.py`, `src/agents/__init__.py`, `src/models/__init__.py`, `src/store/__init__.py`
- [ ] T004 [P] Create `tests/__init__.py`, `tests/unit/__init__.py`, `tests/integration/__init__.py`, `tests/contract/__init__.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

### Models & Enums

- [ ] T005 [P] Create Category enum with display property in `src/models/enums.py` (ACCOUNT_ISSUE, CARD_ISSUE, FRAUD_DISPUTE, SERVICE_REQUEST)
- [ ] T006 [P] Create Priority enum with display property in `src/models/enums.py` (LOW, MEDIUM, HIGH)
- [ ] T007 [P] Create Status enum with display property in `src/models/enums.py` (OPEN, IN_PROGRESS, RESOLVED)
- [ ] T008 Create Ticket dataclass in `src/models/ticket.py` (ticket_id, title, description, category, priority, status, follow_up_date, created_at)
- [ ] T009 [P] Create ActionEntry dataclass in `src/models/action_entry.py` (action_type, ticket_snapshot, timestamp)
- [ ] T010 [P] Create DashboardMetrics dataclass in `src/models/ticket.py` (open_count, high_priority_count, fraud_count, resolved_count)

### Store Layer

- [ ] T011 Create MemoryStore class in `src/store/memory_store.py` with tickets dict, history list, id_counter
- [ ] T012 Implement MemoryStore.get_next_id() returning "TKT-001" format
- [ ] T013 Implement MemoryStore CRUD methods (get_ticket, save_ticket, delete_ticket, get_all_tickets)
- [ ] T014 Implement MemoryStore history methods (push_history, pop_history) with 100-entry cap

### Agent Base

- [ ] T015 Create AgentResult dataclass in `src/agents/base.py` (success, data, message, warning)

### CLI Foundation

- [ ] T016 Create renderer module in `src/cli/renderer.py` with Rich console initialization
- [ ] T017 Implement render_success(), render_error(), render_warning() in `src/cli/renderer.py`
- [ ] T018 Implement render_ticket_table() in `src/cli/renderer.py` with emoji indicators
- [ ] T019 Create prompts module in `src/cli/prompts.py` with category/priority/status selection helpers
- [ ] T020 Create main Typer app in `src/main.py` with welcome banner

### Test Infrastructure

- [ ] T021 Create pytest fixtures in `tests/conftest.py` (store fixture, sample ticket fixtures)

**Checkpoint**: Foundation ready — user story implementation can now begin

---

## Phase 3: User Story 1 — Create Support Ticket (Priority: P1) 🎯 MVP

**Goal**: Users can create tickets through guided prompts with auto-generated IDs and confirmation

**Independent Test**: Run `bankassist create`, answer prompts, verify ticket created with 🎉 confirmation

### Tests for User Story 1

- [ ] T022 [P] [US1] Unit test for TicketManagementAgent.create() in `tests/unit/test_ticket_management_agent.py`
- [ ] T023 [P] [US1] Unit test for FraudSupportAgent.should_escalate() in `tests/unit/test_fraud_support_agent.py`

### Implementation for User Story 1

- [ ] T024 [US1] Implement TicketManagementAgent class in `src/agents/ticket_management.py`
- [ ] T025 [US1] Implement TicketManagementAgent.create() with ID generation and default status
- [ ] T026 [US1] Implement FraudSupportAgent class in `src/agents/fraud_support.py`
- [ ] T027 [US1] Implement FraudSupportAgent.should_escalate() returning True for FRAUD_DISPUTE
- [ ] T028 [US1] Implement guided prompts for create in `src/cli/prompts.py` (title, description, category, priority, follow_up)
- [ ] T029 [US1] Implement `create` command in `src/cli/commands.py` calling TicketManagementAgent and FraudSupportAgent
- [ ] T030 [US1] Implement render_ticket_created() confirmation in `src/cli/renderer.py` with 🎉 emoji
- [ ] T031 [US1] Wire create command to Typer app in `src/main.py`

**Checkpoint**: User Story 1 complete — can create tickets with guided prompts

---

## Phase 4: User Story 2 — View and Filter Tickets (Priority: P2)

**Goal**: Users can view all tickets in formatted table and filter by status/category/priority

**Independent Test**: Create tickets, run `bankassist list` and `bankassist filter --status open`

### Tests for User Story 2

- [ ] T032 [P] [US2] Unit test for TicketManagementAgent.list() in `tests/unit/test_ticket_management_agent.py`
- [ ] T033 [P] [US2] Unit test for TicketManagementAgent.filter() in `tests/unit/test_ticket_management_agent.py`

### Implementation for User Story 2

- [ ] T034 [US2] Implement TicketManagementAgent.list() returning all tickets sorted by created_at
- [ ] T035 [US2] Implement TicketManagementAgent.filter() with status, category, priority params
- [ ] T036 [US2] Implement `list` command in `src/cli/commands.py`
- [ ] T037 [US2] Implement `filter` command in `src/cli/commands.py` with --status, --category, --priority options
- [ ] T038 [US2] Implement render_empty_list() friendly message in `src/cli/renderer.py`
- [ ] T039 [US2] Wire list and filter commands to Typer app in `src/main.py`

**Checkpoint**: User Stories 1 AND 2 complete — can create and view tickets

---

## Phase 5: User Story 3 — Update Ticket Details (Priority: P3)

**Goal**: Users can update description, category, priority, or follow-up date

**Independent Test**: Create ticket, run `bankassist update TKT-001`, verify changes with ✅ confirmation

### Tests for User Story 3

- [ ] T040 [P] [US3] Unit test for TicketManagementAgent.update() in `tests/unit/test_ticket_management_agent.py`
- [ ] T041 [P] [US3] Unit test for TicketManagementAgent.get() in `tests/unit/test_ticket_management_agent.py`

### Implementation for User Story 3

- [ ] T042 [US3] Implement TicketManagementAgent.get() returning single ticket by ID
- [ ] T043 [US3] Implement TicketManagementAgent.update() with partial field updates
- [ ] T044 [US3] Implement update prompts in `src/cli/prompts.py` (skip on Enter)
- [ ] T045 [US3] Implement `update` command in `src/cli/commands.py` with ticket_id argument
- [ ] T046 [US3] Wire update command to Typer app in `src/main.py`

**Checkpoint**: User Story 3 complete — can update tickets

---

## Phase 6: User Story 4 — Resolve Ticket (Priority: P4)

**Goal**: Users can mark tickets as resolved with status change and celebration

**Independent Test**: Create ticket, run `bankassist resolve TKT-001`, verify status Resolved ✅

### Tests for User Story 4

- [ ] T047 [P] [US4] Unit test for TicketManagementAgent.resolve() in `tests/unit/test_ticket_management_agent.py`

### Implementation for User Story 4

- [ ] T048 [US4] Implement TicketManagementAgent.resolve() with status transition and already-resolved check
- [ ] T049 [US4] Implement `resolve` command in `src/cli/commands.py`
- [ ] T050 [US4] Implement render_ticket_resolved() with 🎉 celebration in `src/cli/renderer.py`
- [ ] T051 [US4] Wire resolve command to Typer app in `src/main.py`

**Checkpoint**: User Story 4 complete — can resolve tickets

---

## Phase 7: User Story 5 — Delete Ticket with Confirmation (Priority: P5)

**Goal**: Users can delete tickets with explicit confirmation and fraud warning

**Independent Test**: Create ticket, run `bankassist delete TKT-001`, confirm, verify deleted

### Tests for User Story 5

- [ ] T052 [P] [US5] Unit test for TicketManagementAgent.delete() in `tests/unit/test_ticket_management_agent.py`
- [ ] T053 [P] [US5] Unit test for FraudSupportAgent.get_delete_warning() in `tests/unit/test_fraud_support_agent.py`

### Implementation for User Story 5

- [ ] T054 [US5] Implement TicketManagementAgent.delete() removing ticket from store
- [ ] T055 [US5] Implement FraudSupportAgent.get_delete_warning() returning warning for fraud tickets
- [ ] T056 [US5] Implement delete confirmation prompt in `src/cli/prompts.py`
- [ ] T057 [US5] Implement `delete` command in `src/cli/commands.py` with confirmation and fraud warning
- [ ] T058 [US5] Wire delete command to Typer app in `src/main.py`

**Checkpoint**: User Story 5 complete — can delete tickets with protection

---

## Phase 8: User Story 6 — Undo Last Action (Priority: P6)

**Goal**: Users can undo create, update, delete, resolve operations

**Independent Test**: Delete ticket, run `bankassist undo`, verify ticket restored with 🔄

### Tests for User Story 6

- [ ] T059 [P] [US6] Unit test for UndoRecoveryAgent.push() in `tests/unit/test_undo_recovery_agent.py`
- [ ] T060 [P] [US6] Unit test for UndoRecoveryAgent.pop() in `tests/unit/test_undo_recovery_agent.py`
- [ ] T061 [P] [US6] Unit test for UndoRecoveryAgent.can_undo() in `tests/unit/test_undo_recovery_agent.py`

### Implementation for User Story 6

- [ ] T062 [US6] Implement UndoRecoveryAgent class in `src/agents/undo_recovery.py`
- [ ] T063 [US6] Implement UndoRecoveryAgent.push() recording action with snapshot
- [ ] T064 [US6] Implement UndoRecoveryAgent.pop() restoring previous state
- [ ] T065 [US6] Implement UndoRecoveryAgent.can_undo() and get_history_depth()
- [ ] T066 [US6] Integrate UndoRecoveryAgent.push() into TicketManagementAgent create/update/delete/resolve
- [ ] T067 [US6] Implement `undo` command in `src/cli/commands.py`
- [ ] T068 [US6] Implement render_undo_success() with 🔄 in `src/cli/renderer.py`
- [ ] T069 [US6] Wire undo command to Typer app in `src/main.py`

**Checkpoint**: User Story 6 complete — can undo operations

---

## Phase 9: User Story 7 — Follow-Up Reminders (Priority: P7)

**Goal**: Users can view upcoming and overdue follow-up reminders

**Independent Test**: Create tickets with follow-up dates, run `bankassist reminders`, verify categorization

### Tests for User Story 7

- [ ] T070 [P] [US7] Unit test for FollowUpAgent.get_upcoming() in `tests/unit/test_follow_up_agent.py`
- [ ] T071 [P] [US7] Unit test for FollowUpAgent.get_overdue() in `tests/unit/test_follow_up_agent.py`

### Implementation for User Story 7

- [ ] T072 [US7] Implement FollowUpAgent class in `src/agents/follow_up.py`
- [ ] T073 [US7] Implement FollowUpAgent.get_upcoming() filtering future dates
- [ ] T074 [US7] Implement FollowUpAgent.get_overdue() filtering past dates
- [ ] T075 [US7] Implement FollowUpAgent.set_follow_up() and clear_follow_up()
- [ ] T076 [US7] Implement `reminders` command in `src/cli/commands.py`
- [ ] T077 [US7] Implement render_reminders() with ⚠️ upcoming and 🔴 overdue sections in `src/cli/renderer.py`
- [ ] T078 [US7] Wire reminders command to Typer app in `src/main.py`

**Checkpoint**: User Story 7 complete — can view reminders

---

## Phase 10: User Story 8 — Banking Summary Dashboard (Priority: P8)

**Goal**: Users can view operational metrics (open, high-priority, fraud, resolved counts)

**Independent Test**: Create various tickets, run `bankassist dashboard`, verify counts match

### Tests for User Story 8

- [ ] T079 [P] [US8] Unit test for InsightAgent.get_dashboard() in `tests/unit/test_insight_agent.py`

### Implementation for User Story 8

- [ ] T080 [US8] Implement InsightAgent class in `src/agents/insight.py`
- [ ] T081 [US8] Implement InsightAgent.get_dashboard() calculating DashboardMetrics
- [ ] T082 [US8] Implement `dashboard` command in `src/cli/commands.py`
- [ ] T083 [US8] Implement render_dashboard() with emoji counts in `src/cli/renderer.py`
- [ ] T084 [US8] Wire dashboard command to Typer app in `src/main.py`

**Checkpoint**: User Story 8 complete — can view dashboard

---

## Phase 11: User Story 9 — CLI Help System (Priority: P9)

**Goal**: Users can access help for all commands with usage examples

**Independent Test**: Run `bankassist --help` and `bankassist create --help`

### Implementation for User Story 9

- [ ] T085 [US9] Add docstrings to all commands in `src/cli/commands.py` for Typer help generation
- [ ] T086 [US9] Configure Typer app help panel with BankAssist branding in `src/main.py`
- [ ] T087 [US9] Add `--version` option to Typer app

**Checkpoint**: User Story 9 complete — help available for all commands

---

## Phase 12: Polish & Cross-Cutting Concerns

**Purpose**: Final quality improvements

- [ ] T088 [P] Add input validation edge cases (empty title, invalid date format) to TicketManagementAgent
- [ ] T089 [P] Implement graceful exit on Ctrl+C in prompts
- [ ] T090 [P] Integration test for full ticket lifecycle in `tests/integration/test_cli_workflows.py`
- [ ] T091 [P] Contract tests verifying Subagent return types in `tests/contract/test_subagent_contracts.py`
- [ ] T092 Run quickstart.md validation checklist manually
- [ ] T093 Final code review for constitution compliance (no business logic in CLI)

---

## Dependencies & Execution Order

### Phase Dependencies

```
Phase 1 (Setup) ────────► Phase 2 (Foundational) ────────► User Stories (Phases 3-11)
                                    │
                                    ▼
                         All user stories can run
                         in parallel after Phase 2
```

### Task Dependencies Within User Stories

```
Tests (T0xx) ──► Models (if any) ──► Agent methods ──► CLI commands ──► Wire to main.py
```

### Parallel Opportunities

| Phase | Parallel Tasks |
|-------|---------------|
| Phase 1 | T003, T004 |
| Phase 2 | T005, T006, T007, T009, T010 |
| Each US | Test tasks marked [P] |
| Phase 12 | T088, T089, T090, T091 |

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1 (Create Ticket)
4. **STOP and VALIDATE**: Test `bankassist create` works independently
5. Demo if ready

### Incremental Delivery

1. Setup + Foundational → Foundation ready
2. Add US1 (Create) → MVP!
3. Add US2 (View/Filter) → Can browse tickets
4. Add US3-5 (Update/Resolve/Delete) → Full CRUD
5. Add US6 (Undo) → Error recovery
6. Add US7-8 (Reminders/Dashboard) → Operational visibility
7. Add US9 (Help) → Polished UX

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing (Red-Green-Refactor)
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Constitution compliance: ALL business logic in Subagents, CLI does routing and rendering only
