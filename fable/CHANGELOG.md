# Changelog

## [2.1.3]

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## [2.1.2]

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## [2.1.1] - 2026-08-04

- Declared the Google API and graph-visualization clients as Downloader-managed requirements so clean installations load successfully.
- Removed runtime package installation from cog import and load paths.

## [2.1.0] - 2026-07-16

- Added standalone Red-Web-Dashboard integration for viewing visible commands and current server configuration.
- Replaced the Flaticon footer image with a pinned, centrally attributed Twemoji book graphic.
- Rejected visible prefix-message service-account keys in favor of the private slash-command option and removed misleading encrypted-storage wording.


## [2.0.1] - 2026-07-09

- Renamed the repository package folder from `Fable` to `fable` to match Red cog naming standards.
- New installs should use `[p]cog install taakoscogs fable` and `[p]load fable`.
- Existing Fable settings and records are preserved because the cog's Config identifier did not change.
All notable changes to the Fable cog will be documented in this file.

## [2.0.0] - 2025-04-21

### ✨ New Features

- 🎭 **Enhanced Character Development**

  - Character milestones and development tracking
  - Personal story arcs and plot progression
  - Timeline visualization for character growth
  - Customizable milestone categories

- 👥 **Advanced Relationships**

  - Relationship intensity tracking (1-5 scale)
  - Historical relationship changes
  - Visual relationship graphs
  - Family connections tracking

- 🗺️ **Location System**

  - Create and manage RP locations
  - Track character visits
  - Connect related locations
  - Visual location maps with custom icons
  - Link events to specific places

- 📊 **Visualization Features**

  - Interactive character timelines
  - Relationship network graphs
  - Location connection maps
  - Custom icons and color coding

- 📑 **Enhanced Exports**
  - Beautiful Google Docs formatting
  - Timeline exports with icons
  - Relationship visualizations
  - Location maps and details

### 🛠️ Improvements

- 🎨 More visually appealing embeds
- 📱 Full slash command support
- 🔍 Better search and filter options
- 🎯 Streamlined character creation with templates

### 📚 Documentation

- Added detailed command examples
- Improved setup instructions
- New visualization guide
- Template usage documentation

## [1.0.0] - 2025-01-01

### ✨ Initial Release

- 🎭 Basic character profiles
- 🔗 Simple relationship tracking
- 📝 Event logging
- 🌍 Collaborative lore system
- 📤 Google Sheets sync
