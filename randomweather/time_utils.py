from __future__ import annotations

from datetime import datetime, timedelta

import pytz


def validate_timezone(configured_timezone: str) -> str:
    """Validate the configured timezone against pytz timezones."""
    if configured_timezone in pytz.all_timezones:
        return configured_timezone
    return "America/Chicago"  # Default to US Central Time


def get_seconds_until_target(
    current_time: datetime,
    target_hour: int,
    target_minute: int,
) -> int:
    """Calculate seconds until the next occurrence of a target time."""
    current_seconds = current_time.hour * 3600 + current_time.minute * 60 + current_time.second
    target_seconds = target_hour * 3600 + target_minute * 60

    if target_seconds <= current_seconds:
        return (24 * 3600) - (current_seconds - target_seconds)
    return target_seconds - current_seconds


def should_post_now(
    current_time: datetime,
    target_hour: int,
    target_minute: int,
) -> bool:
    """
    Check if we should post at the current time.
    Allows for a 1-minute window to avoid missing the exact time.
    """
    return current_time.hour == target_hour and current_time.minute == target_minute and current_time.second < 60


def daily_post_due(
    now: datetime,
    target_hour: int,
    target_minute: int,
    last_refresh: float,
    *,
    max_late_seconds: int = 30 * 60,
) -> float | None:
    """Return today's scheduled timestamp if the daily post is due and not yet made, else ``None``.

    Replaces an exact-minute match: a tick delayed past the minute (slow pass, restart, event-loop
    stall) used to skip the day's post entirely. Now any tick up to ``max_late_seconds`` after the
    scheduled time posts it once. ``last_refresh`` (set only after a successful post, and reset
    when the schedule changes) is the dedupe: once anything has posted since the scheduled time,
    the daily post is not made again. A bot down longer than the window does not post stale weather.
    """
    scheduled = now.replace(hour=target_hour, minute=target_minute, second=0, microsecond=0)
    if now < scheduled or (now - scheduled).total_seconds() > max_late_seconds:
        return None
    stamp = scheduled.timestamp()
    return stamp if last_refresh < stamp else None


def calculate_next_refresh_time(
    last_refresh: float,
    refresh_interval: int | None,
    refresh_time: str | None,
    time_zone: str,
) -> datetime:
    """
    Calculate the next refresh time based on the configuration.

    Args:
        last_refresh: Timestamp of last refresh
        refresh_interval: Interval in seconds between refreshes
        refresh_time: Daily refresh time in HHMM format
        time_zone: Timezone string (e.g., 'UTC', 'America/New_York')

    Returns:
        datetime: The next scheduled refresh time
    """
    tz = pytz.timezone(time_zone)
    now = datetime.now().astimezone(tz)

    if refresh_interval:
        # For intervals, use now as the base if no last refresh
        base_time = datetime.fromtimestamp(last_refresh).astimezone(tz) if last_refresh else now

        next_post_time = base_time + timedelta(seconds=refresh_interval)
        # If next post would be in the past, add intervals until it's in the future
        while next_post_time <= now:
            next_post_time += timedelta(seconds=refresh_interval)

    elif refresh_time:
        # Parse the refresh time (military time HHMM)
        target_hour = int(refresh_time[:2])
        target_minute = int(refresh_time[2:])

        # Check if we should post right now
        if should_post_now(now, target_hour, target_minute):
            return now

        # Set up next post time at the target hour/minute
        next_post_time = now.replace(
            hour=target_hour,
            minute=target_minute,
            second=0,
            microsecond=0,
        )

        # If this time has already passed today, move to tomorrow
        if next_post_time <= now:
            next_post_time += timedelta(days=1)

    else:
        # Default to next midnight in the specified timezone
        next_post_time = now.replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0,
        ) + timedelta(days=1)

    return next_post_time
