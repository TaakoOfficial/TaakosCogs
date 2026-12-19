# Changelog

## 1.2.2

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.2.1

- Fixed: a failed review-queue notice is retried on the next pass instead of being suppressed for 24 hours; one guild's error no longer stops the loop.

## 1.2.0

- Added helpful/outdated/unclear feedback, aliases, stale review notices, review acknowledgements, bounded unanswered-search reporting, schema migrations, concurrency-safe imports, and OperationsCenter auditing.

## 1.1.0

- Added optional manual and automatic ForumFlow accepted-answer capture, source deduplication, integration status, and dashboard controls.

## 1.0.0

- Initial capture, drafts, separated publishing, local search, tags, revisions, retirement, related-entry suggestions, source links, JSON export, and dashboard settings.
