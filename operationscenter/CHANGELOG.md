# Changelog

## 1.0.2

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.0.1

- Fixed: queued integration retries are leased rather than removed while their handler runs, so a restart mid-handler no longer loses them; retry-pass failures are now logged instead of silently suppressed, and a stopped retry loop restarts itself.

## 1.0.0

- Initial unified status, guided setup, bounded integration audit, per-source failure routes and quiet mode, durable retry queue, commands, and dashboard.
