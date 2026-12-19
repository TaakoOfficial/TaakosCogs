# Changelog

## 1.3.1

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.3.0 - 2026-07-16

- Reorganized the dashboard into responsive Active Channels, Settings, and Maintenance tabs that remain selected after form submissions.
- Made voice-state automation respect Red's per-guild cog-disable state.

## 1.2.0

- Added Red-Web-Dashboard integration for TempVoice settings, active channel review, control panel resend, and empty-channel cleanup.

## 1.1.0

- Added a native Discord member picker to transfer, permit, and remove modals.
- Retained mention/ID text input fallback for older Discord.py versions.

## 1.0.0

- Initial release.
- Added join-to-create temporary voice channels.
- Added embedded control panels with rename, lock/unlock, user limit, transfer, permit, remove, and claim controls.
- Added automatic cleanup for empty temporary voice channels.
