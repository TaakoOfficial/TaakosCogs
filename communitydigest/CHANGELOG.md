# Changelog

## 1.0.3

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.0.2

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.0.1

- Fixed: a failure on a later digest part no longer re-posts the first part every pass; one guild's error no longer stops the loop for every guild, and a stopped loop restarts itself.

## 1.0.0

- Initial release with provider-free text/forum recaps, activity totals, discussion highlights, popular links, previews, scheduled posting, privacy-conscious aggregation, and dashboard configuration.
