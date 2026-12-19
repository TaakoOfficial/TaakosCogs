# Changelog

## 1.4.3

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.4.2

- Fixed: the reward role is now rejected when it is @everyone, integration-managed, or the bot lacks Manage Roles, with the specific reason shown, instead of being saved and failing silently at finalize.

## 1.4.1

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.4.0

- Fixed lost updates: RSVPs, withdrawals, check-ins and staff changes made while a reminder or another command was running are no longer overwritten, the capacity limit can no longer be exceeded by simultaneous RSVPs, and concurrent event creation can no longer hand out duplicate event IDs. All event changes now go through one locked store, and Discord calls happen after the lock is released.
- A failure while sending reminders in one server no longer stops reminders for every other server, and is now logged.

## 1.3.0

- Added reusable event templates, recurrence-series inspection and cancellation, aggregate attendance analytics, attendee cancellation notices, schema migrations, concurrency-safe event IDs, and OperationsCenter auditing.

## 1.2.0

- Added a bounded draft creation service and source links for optional DecisionLedger review events.

## 1.1.0

- Added bounded recurring draft creation, event duration, IANA timezone configuration, RFC 5545 calendar export, and native Discord scheduled-event creation.

## 1.0.0

- Initial release with persistent controls, capacity-aware RSVP, FIFO waitlists and promotion, reminder scheduling, time-bounded check-in, staff check-in, finalization, reward roles, no-shows, CSV export, privacy deletion, and dashboard configuration.
