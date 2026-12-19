# Changelog

## 1.2.2

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.2.1

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.2.0

- Added a stored KnowledgeGarden backlink service for accepted-answer imports.

## 1.1.0

- Added an optional solved-answer event for KnowledgeGarden. ForumFlow remains independent when KnowledgeGarden is not loaded.

## 1.0.0

- Initial release with tracked forums, persistent controls, assignments, accepted answers, state tags, stale queues, metrics, CSV export, privacy deletion, and dashboard configuration.
