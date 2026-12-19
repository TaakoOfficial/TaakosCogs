# 🌦️ RandomWeather Changelog

## [2.4.4]

- Internal: the dashboard page uses the shared dashboard helpers (permission check, form, value and CSRF handling) instead of its own copy. No visible change.

## [2.4.3]

- Fixed: the daily post is no longer skipped when a one-minute tick is delayed; it now posts once if the scheduled time passed within the last 30 minutes and nothing has posted since. The loop waits for the bot to be ready in `before_loop` instead of inside every pass.

## [2.4.2]

- Internal: the dashboard page now uses the shared dashboard helpers (permission check, form and CSRF handling) instead of its own copy. No visible change, except that a numeric 0 or boolean false sent as JSON is now read as "0"/"False" rather than an empty value.

## [v2.4.1] - 2026-08-04

- Removed the legacy runtime `pip` installer; Downloader now owns the declared `pytz` dependency.

## [v2.4.0] - 2026-07-16

- Added standalone Red-Web-Dashboard integration for viewing visible commands and current server configuration.
- Replaced Flaticon weather thumbnails with pinned, centrally attributed Twemoji graphics while preserving condition-specific thumbnails.
- Standardized logging under `red.taakoscogs.randomweather`.
- Assigned a unique Config identifier and added an automatic, verified, one-time migration that preserves existing guild settings under the legacy identifier for rollback.


## [v2.3.1] - 2026-07-09

- Renamed the repository package folder from `RandomWeather` to `randomweather` to match Red cog naming standards.
- New installs should use `[p]cog install taakoscogs randomweather` and `[p]load randomweather`.
- Existing weather settings and tracker data are preserved because the cog's Config identifier did not change.

## [v2.3.0] - 2025-05-12

### ✨ New Features

- Added dramatic emergency alert embeds for extreme weather events
- Implemented danger level indicators for different extreme conditions
- Added safety recommendations tailored to each extreme weather type
- Created visual distinction between normal and extreme weather alerts
- Added admin command to force extreme weather events (`/rweather extreme` or `[p]rweather extreme`)

### 🎨 Visual Improvements

- Added eye-catching warning elements to extreme weather alerts
- Included alert banners and warning icons for extreme conditions
- Used condition-specific colors for alert embeds
- Enhanced visual impact with bold formatting and emergency styling

## [v2.2.2] - 2025-05-12

### ✨ New Features

- Added "Flash Freeze 🥶" extreme weather event for winter
- Added "Light Snow ❄️" normal weather condition to increase winter snow variety
- Enhanced winter weather diversity with more snow-related conditions

### 🎨 Visual Improvements

- Updated all extreme weather icons with higher quality versions
- Added distinct icon for Light Snow
- Improved visual distinction between weather types

## [v2.2.1] - 2025-05-12

### 🛠️ Improvements

- Enhanced extreme weather with seasonal patterns:
  - Tornadoes occur more frequently in spring
  - Hurricanes and typhoons peak in summer and early fall
  - Lightning storms more common in spring and summer
  - Ice storms appear primarily in winter
- Renamed "Colored Fog" to "Heavy Smog" for clarity
- Base extreme events (Acid Rain, Heavy Smog, Blood Fog, Noxious Gas) can appear in any season

## [v2.2.0] - 2025-05-12

### ✨ New Features

- Added 10 rare extreme weather events:
  - Typhoon 🌀
  - Flash Flooding 🌊
  - Acid Rain ☢️
  - Hurricane 🌀
  - Tornado 🌪️
  - Ice Storm 🧊
  - Heavy Smog 🟣
  - Blood Fog 🔴
  - Lightning Storm ⚡
  - Noxious Gas ☁️
- Customized wind speeds and visibility for extreme conditions
- Added unique icons for all new weather types

## [v2.1.1] - 2025-04-15

### 🛠️ Improvements

- Switched license to AGPLv3 for stronger copyleft and attribution.
- Improved input validation and error handling for all commands.
- Added type hints to all methods and commands.
- Cleaned up code and removed unnecessary comments.

### 📚 Documentation

- Updated LICENSE file to AGPLv3.

## [v2.1.0] - 2025-04-15

### ✨ New Features

- Enhanced weather generation with realistic seasonal patterns
- Added smart condition-based calculations for humidity and visibility
- Improved wind speed variation based on weather conditions
- Added beautiful weather condition icons from Flaticon
- Added proper heat index and wind chill calculations

### 🛠️ Improvements

- Weather conditions now reflect realistic seasonal probabilities
- Temperature ranges now adapt to each season
- Weather elements (temp, humidity, wind) now properly influence each other
- Embeds now show more organized and detailed information
- Footer now includes attribution for Flaticon icons

## [v2.0.1] - 2025-04-14

### 🛠️ Improvements

- Improved scheduled weather update logic: updates now always respect the configured interval or set time, even after restarts or delays.
- Fixed issue where weather updates could drift or jump a day if the bot was restarted or delayed.

## v1.2.0

### Added

- Added `[p]rweather force` command to immediately post a weather update to the configured channel.

## v1.1.0

### Added

- Added the ability to set a custom embed color using `[p]rweather setcolor <color>`.
- Added a toggle for the footer in the weather embed using `[p]rweather togglefooter`.

### Updated

- Enhanced the `info` command to display all current settings, including:
  - Refresh Mode
  - Time Until Next Refresh
  - Time Zone
  - Update Channel
  - Role Tagging
  - Embed Color
  - Footer Status
  - Current Season

---

## v1.0.0

### Added

- Initial release of the `RandomWeather` cog.
- Features include:
  - Seasonal weather generation based on the user's time zone.
  - Customizable updates with role tagging and channel configuration.
  - Automatic weather refresh with user-defined intervals or specific times.
  - Persistent settings across bot restarts.
