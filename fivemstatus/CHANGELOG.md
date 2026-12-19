# Changelog

## 1.3.4

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.3.3

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.3.2

- Fixed: a transient Discord error while looking up the status panel no longer posts a new panel every minute; a new one is posted only when the old message is really gone.

## 1.3.1

- Security: server status requests refuse private/loopback/link-local hosts (including via DNS and redirects), so a server address can no longer be used to probe the bot host's internal network.

## 1.3.0 - 2026-07-16

- Added standalone Red-Web-Dashboard integration for viewing visible commands and current server configuration.


## 1.2.1

- Renamed the repository package folder from `FiveMStatus` to `fivemstatus` to match Red cog naming standards.
- New installs should use `[p]cog install taakoscogs fivemstatus` and `[p]load fivemstatus`.
- Existing server status panel settings are preserved because the cog's Config identifier did not change.

## 1.2.0

- Added native `/fivemstatus` subcommands for the complete prefix command group.

## 1.1.0

- Added `[p]fivem joincode`, with `cfxjoin` and `cfxcode` aliases, to set the Join Server button from a CFX join code or URL.
- Changed the panel's connect button label to `Join Server`.
- Kept automatic `cfx.re/join` buttons available for configured CFX join-code servers, even while the server is offline.

## 1.0.0

- Initial FiveM status panel cog.
- Added live status message refreshes, FiveM endpoint polling, player counts, connect command, restart countdowns, observed uptime, custom images, and link buttons.
