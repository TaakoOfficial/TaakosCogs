# Changelog

## 1.1.2

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.1.1

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.1.0

- Added a bounded staff scheduling context service used optionally by DecisionLedger owner assignments.

## 1.0.0

- Initial release with shifts, availability, leave, on-call rotation, handoffs, reports, exports, privacy deletion, audit logging, and dashboard configuration.
