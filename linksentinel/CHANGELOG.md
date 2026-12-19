# Changelog

## 1.0.2

- Fixed: any error while checking one link or guild no longer aborts the whole scan; results are saved before alerts are sent (no repeat alerts after a crash) and merged so links added or edited during a scan are kept.

## 1.0.1

- Security: closed a DNS-rebinding gap in link checks and the TLS expiry probe. The address that is validated is now the address that is connected to, and every redirect hop is re-validated.

## 1.0.0

- Initial release with HTTP checks, redirects, TLS expiry, channel discovery, scheduled scans, recovery alerts, CSV exports, and dashboard configuration.
