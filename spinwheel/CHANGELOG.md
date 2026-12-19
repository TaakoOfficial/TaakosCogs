# Changelog

## 1.0.2

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## 1.0.1 - 2026-07-16

- Assigned a unique Config identifier and added an automatic, verified, one-time migration that preserves existing guild settings under the legacy identifier for rollback.

## 1.0.0

- Added visibly animated wheel rendering inside Discord messages, including a smaller animated retry before the static-image upload fallback.
- The channel message now announces that it is spinning, plays once, and settles into the exact final result image instead of looping forever.
- Replaced the undersized boxed labels with adaptive radial typography, cross-platform TrueType font discovery, automatic contrast, and cleaner high-entry rendering.
- Added secure random winner selection with independently randomized spin length.
- Added instant and saved wheels through prefix and slash commands.
- Added eight built-in color themes and custom hex palettes.
- Added optional winner removal, default wheels, member access controls, and configurable entry limits.
- Added a standalone visual Red-Web-Dashboard builder, saved-wheel editor, and browser spinner.
