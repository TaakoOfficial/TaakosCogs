# Changelog

## 1.0.2

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.0.1

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.0.0

- Initial release with member snapshots, multi-role campaigns, reviewer attestations, completion queues, separately confirmed enforcement, evidence logs, CSV exports, privacy deletion, and dashboard configuration.
