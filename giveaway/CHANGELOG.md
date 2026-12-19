# Changelog

## 1.2.2

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.2.1

- Fixed: if the winners announcement fails to send (rate limit, 5xx), it is now retried every 30 seconds for up to an hour instead of being lost after the giveaway was already marked ended. Announcement failures no longer surface as errors from the end command.

## 1.2.0 - 2026-07-16

- Reorganized the dashboard into responsive Overview, Create, and Manage tabs that remain selected after form submissions.

## 1.1.1

- Renamed the repository package folder from `Giveaway` to `giveaway` to match Red cog naming standards.
- New installs should use `[p]cog install taakoscogs giveaway` and `[p]load giveaway`.
- Existing giveaway settings and tracked giveaway records are preserved because the cog's Config identifier did not change.

## 1.1.0

- Added Red-Web-Dashboard third-party integration for Giveaway.
- Added dashboard controls for starting giveaways, attaching existing messages, ending, cancelling, rerolling, refreshing status messages, and viewing tracked giveaway records.

## 1.0.0

- Initial release
- Added timed reaction-based giveaways
- Added automatic ending, cancellation, rerolls, and active giveaway listing
