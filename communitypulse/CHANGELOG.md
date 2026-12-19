# Changelog

## 1.0.4

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.0.3

- Fixed: a data-erasure request that arrives while buffered activity is being flushed can no longer be undone by that flush (the erased member's record is not re-created), and the flush now updates the member dict atomically so it cannot overwrite join/leave edits made at the same time.

## 1.0.2

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.0.1

- Fixed: a failed write no longer loses the buffered activity counts (they are restored and retried), and one guild's error no longer aborts the flush for the rest.

## 1.0.0

- Initial release with opt-in content-free activity tracking, buffered writes, onboarding funnels, cohorts, churn, inactivity queues, role adoption, CSV export, privacy deletion, and dashboard configuration.
