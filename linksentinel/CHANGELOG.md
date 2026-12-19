# Changelog

## 1.0.4

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.0.3

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## 1.0.2

- Fixed: any error while checking one link or guild no longer aborts the whole scan; results are saved before alerts are sent (no repeat alerts after a crash) and merged so links added or edited during a scan are kept.

## 1.0.1

- Security: closed a DNS-rebinding gap in link checks and the TLS expiry probe. The address that is validated is now the address that is connected to, and every redirect hop is re-validated.

## 1.0.0

- Initial release with HTTP checks, redirects, TLS expiry, channel discovery, scheduled scans, recovery alerts, CSV exports, and dashboard configuration.
