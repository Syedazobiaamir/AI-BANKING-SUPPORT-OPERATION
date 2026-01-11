# Quickstart: BankAssist Ops CLI — Phase I

**Feature**: 001-support-ticket-cli
**Date**: 2026-01-10

## Prerequisites

- Python 3.10 or higher
- Terminal with emoji support (Windows Terminal, iTerm2, most Linux terminals)
- Terminal width of at least 80 characters

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd bankassist-cli

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# or: venv\Scripts\activate  # Windows

# Install dependencies
pip install -e .

# Verify installation
bankassist --help
```

## Basic Usage

### Create a Support Ticket

```bash
$ bankassist create
```

The CLI will guide you through ticket creation:

```
📝 Ticket title: Card blocked during travel
📄 Description: Customer card was declined at hotel in Paris
📂 Category [Account Issue/Card Issue/Fraud / Dispute/Service Request]: Card Issue
🎯 Priority [Low/Medium/High]: Medium
📅 Follow-up date (YYYY-MM-DD, optional): 2026-01-15

🎉 Ticket created successfully!
┌─────────────────────────────────────────┐
│ TKT-001: Card blocked during travel     │
│ Status: Open ⏳                         │
│ Category: Card Issue 💳                 │
│ Priority: Medium 🟡                     │
│ Follow-up: 2026-01-15                   │
└─────────────────────────────────────────┘
```

### View All Tickets

```bash
$ bankassist list
```

Output:
```
📋 Support Tickets (3 total)
┌─────────┬──────────────────────────┬────────────────────┬──────────┬─────────────┬────────────┐
│ ID      │ Title                    │ Category           │ Priority │ Status      │ Follow-up  │
├─────────┼──────────────────────────┼────────────────────┼──────────┼─────────────┼────────────┤
│ TKT-003 │ Suspicious transaction   │ Fraud / Dispute 🚨 │ High 🔴  │ Open ⏳     │ 2026-01-11 │
│ TKT-002 │ Statement not received   │ Service Request 🧾 │ Low 🟢   │ In Progress │ —          │
│ TKT-001 │ Card blocked during...   │ Card Issue 💳      │ Medium 🟡│ Open ⏳     │ 2026-01-15 │
└─────────┴──────────────────────────┴────────────────────┴──────────┴─────────────┴────────────┘
```

### Filter Tickets

```bash
# Filter by status
$ bankassist filter --status open

# Filter by category
$ bankassist filter --category fraud

# Filter by priority
$ bankassist filter --priority high

# Combine filters
$ bankassist filter --status open --priority high
```

### Update a Ticket

```bash
$ bankassist update TKT-001
```

The CLI prompts for fields to update (press Enter to skip):

```
📝 New title (Enter to skip):
📄 New description (Enter to skip): Customer called back, issue persists
🎯 New priority [Low/Medium/High] (Enter to skip): High
📅 New follow-up date (Enter to skip):

✅ Ticket TKT-001 updated successfully!
```

### Resolve a Ticket

```bash
$ bankassist resolve TKT-001
```

Output:
```
🎉 Ticket TKT-001 resolved!
┌─────────────────────────────────────────┐
│ TKT-001: Card blocked during travel     │
│ Status: Resolved ✅                     │
└─────────────────────────────────────────┘
```

### Delete a Ticket

```bash
$ bankassist delete TKT-002
```

Output:
```
⚠️ Are you sure you want to delete TKT-002: "Statement not received"? [y/N]: y
✅ Ticket TKT-002 deleted.
```

For fraud tickets, an additional warning appears:
```
⚠️ WARNING: This is a Fraud / Dispute case. Deletion will remove all case history.
⚠️ Are you sure you want to delete TKT-003? [y/N]:
```

### Undo Last Action

```bash
$ bankassist undo
```

Output:
```
🔄 Undid: delete TKT-002
Ticket "Statement not received" has been restored.
```

### View Follow-Up Reminders

```bash
$ bankassist reminders
```

Output:
```
📅 Follow-Up Reminders

⚠️ OVERDUE (1)
┌─────────┬──────────────────────────┬────────────┐
│ ID      │ Title                    │ Due        │
├─────────┼──────────────────────────┼────────────┤
│ TKT-003 │ Suspicious transaction   │ 2026-01-09 │ 🔴 1 day overdue
└─────────┴──────────────────────────┴────────────┘

📋 UPCOMING (1)
┌─────────┬──────────────────────────┬────────────┐
│ ID      │ Title                    │ Due        │
├─────────┼──────────────────────────┼────────────┤
│ TKT-001 │ Card blocked during...   │ 2026-01-15 │ ⚠️ in 5 days
└─────────┴──────────────────────────┴────────────┘
```

### View Dashboard

```bash
$ bankassist dashboard
```

Output:
```
📊 BankAssist Operations Dashboard
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

📋 Total Open Tickets:    2
🔴 High Priority:         1
🚨 Fraud Cases:           1
✅ Resolved:              1

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

### Get Help

```bash
# General help
$ bankassist --help

# Command-specific help
$ bankassist create --help
$ bankassist filter --help
```

## Command Reference

| Command | Description |
|---------|-------------|
| `create` | Create a new support ticket (guided prompts) |
| `list` | View all tickets in a table |
| `filter` | Filter tickets by status, category, or priority |
| `update <id>` | Update an existing ticket |
| `resolve <id>` | Mark a ticket as resolved |
| `delete <id>` | Delete a ticket (with confirmation) |
| `undo` | Undo the last action |
| `reminders` | View upcoming and overdue follow-ups |
| `dashboard` | View operational summary |
| `--help` | Show help information |

## Validation Checklist

After implementation, verify these scenarios work:

- [ ] Create ticket with all fields
- [ ] Create fraud ticket → auto-High priority
- [ ] View empty ticket list (friendly message)
- [ ] Filter by each criterion
- [ ] Update ticket description
- [ ] Resolve ticket
- [ ] Delete normal ticket
- [ ] Delete fraud ticket (extra warning)
- [ ] Undo each operation type
- [ ] View reminders (upcoming + overdue)
- [ ] Dashboard shows accurate counts
- [ ] Help displays for all commands
- [ ] Invalid input shows friendly error (no crash)
