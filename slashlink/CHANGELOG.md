# Changelog

## 1.1.2

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.1.1

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.1.0 - 2026-07-16

- Added standalone Red-Web-Dashboard integration for viewing visible commands and current server configuration.


## 1.0.1

- Renamed the repository package folder from `SlashLink` to `slashlink` to match Red cog naming standards.
- New installs should use `[p]cog install taakoscogs slashlink` and `[p]load slashlink`.
- Existing SlashLink settings are preserved because the cog's Config identifier did not change.

## 1.0.0

- Added one generated application-command gateway for each loaded prefix-only cog.
- Integrated generated commands with Red's built-in slash list, enablecog, disablecog, and sync workflow.
- Added permission-aware command autocomplete and original prefix-command invocation.
