# Changelog

## 1.2.2

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.2.1

- Fixed: reminders no longer overwrite decisions edited while the reminder was sending (only the reminded decisions are stamped), and one guild's error no longer stops reminders for the rest.

## 1.2.0

- Added proposal templates, approval quorum and evidence policies, risk/dependency/supersession relationships, recurring review cycles, overdue/review reminders, schema migration defaults, concurrency-safe ID allocation and imports, and optional OperationsCenter auditing.

## 1.1.0

- Added optional SuggestionBox and OpsRoom imports, duplicate-safe source backlinks, StaffOps owner context, EventCheckin review drafts, integration status, automation toggles, and evidence-author privacy deletion.

## 1.0.0

- Initial proposals, separated approvals, lifecycle validation, ownership, due dates, evidence, outcomes, history, CSV export, and dashboard settings.
