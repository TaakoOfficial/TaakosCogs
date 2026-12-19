# Changelog

## 1.0.3

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.0.2

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.0.1

- Fixed: one guild's error no longer stops scheduled retention for every guild, and a stopped loop restarts itself.

## 1.0.0

- Initial release with per-channel retention, preview mode, bounded and confirmed enforcement, pinned-message protection, audit summaries, privacy requests, privacy deletion, and a safe-mode-only dashboard.
