# Changelog

## 1.2.2

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.2.1

- Fixed: findings are remembered only after they were reported, so a failed report is retried instead of being lost; one guild's error no longer stops scheduled scans.

## 1.2.0

- Added scheduled change-only scans, new/resolved finding reports, channel permission validation, schema migration state, and optional OperationsCenter auditing.

## 1.1.0

- Added optional configuration checks for SecretSentinel, KnowledgeGarden, DecisionLedger, SuggestionBox, EventCheckin, and ForumFlow plus a cog coverage command.

## 1.0.0

- Initial read-only diagnostics, exports, finding suppression, and dashboard status.
