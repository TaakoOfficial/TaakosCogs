# Changelog

## 1.0.4

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.0.3

- Fixed: tier roles are now rejected when they are @everyone, integration-managed, or the bot lacks Manage Roles, with the specific reason shown, instead of being saved and failing silently on every sync.

## 1.0.2

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.0.1

- Fixed: reconciling no longer writes back a stale copy of the subscriber list, which could undo edits and data erasures made while it ran; one guild's error no longer stops syncing for the rest.

## 1.0.0

- Initial provider-neutral release with tier mappings, grants, renewals, revocations, expirations, grace periods, hourly role reconciliation, CSV import/export, audits, privacy deletion, and dashboard configuration.
