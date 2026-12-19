# Changelog

## 1.2.2

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.2.1

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.2.0

- Added a concurrency-safe optional incident creation service for integrations such as SecretSentinel.

## 1.1.0

- Added an isolated incident lookup and optional resolution event for DecisionLedger follow-up imports.

## 1.0.0

- Initial release with incident channels, severity/status, commanders, timelines, stakeholder updates, actions, postmortems, archive handling, privacy deletion, and dashboard configuration.
