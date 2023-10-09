"""Sunrise/sunset helpers."""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Iterable

from astral import LocationInfo
from astral.sun import dawn, dusk, sun


def midday_for(timestamp: datetime) -> datetime:
    """Return the local midday timestamp for the given date."""
    return timestamp.replace(hour=12, minute=0, second=0, microsecond=0)


def minutes_since_noon(now: datetime | None = None) -> int:
    """
    Calculate the number of minutes since noon today.
    If before noon, calculate minutes since noon yesterday.
    """
    stamp = now or datetime.now()
    midday = midday_for(stamp)
    anchor = midday if stamp >= midday else midday - timedelta(days=1)
    return int((stamp - anchor).total_seconds() // 60)


def get_sun_times(now: datetime, tz, lat: float, lon: float):
    """Return sunrise and sunset datetimes for the given date and location."""
    observer = LocationInfo(latitude=lat, longitude=lon).observer
    events = sun(observer, date=now.date(), tzinfo=tz)
    return events["sunrise"], events["sunset"]


def get_sun_events(day: date, tz, lat: float, lon: float):
    """Return a dict with sunrise, sunset, noon, dawn, and dusk for a date."""
    observer = LocationInfo(latitude=lat, longitude=lon).observer
    return sun(observer, date=day, tzinfo=tz)


def is_daylight(now: datetime, tz, lat: float, lon: float) -> bool:
    """Return True if the timestamp is between sunrise and sunset."""
    sunrise, sunset = get_sun_times(now, tz, lat, lon)
    return sunrise <= now <= sunset


def get_twilight_times(
    day: date, tz, lat: float, lon: float
) -> dict[str, datetime | None]:
    """
    Return civil, nautical, and astronomical dawn/dusk times.

    Some events may not occur at extreme latitudes or seasons; those are returned
    as None.
    """
    observer = LocationInfo(latitude=lat, longitude=lon).observer

    def _safe(call):
        try:
            return call()
        except ValueError:
            return None

    return {
        "civil_dawn": _safe(lambda: dawn(observer, date=day, tzinfo=tz, depression=6)),
        "civil_dusk": _safe(lambda: dusk(observer, date=day, tzinfo=tz, depression=6)),
        "nautical_dawn": _safe(lambda: dawn(observer, date=day, tzinfo=tz, depression=12)),
        "nautical_dusk": _safe(lambda: dusk(observer, date=day, tzinfo=tz, depression=12)),
        "astronomical_dawn": _safe(
            lambda: dawn(observer, date=day, tzinfo=tz, depression=18)
        ),
        "astronomical_dusk": _safe(
            lambda: dusk(observer, date=day, tzinfo=tz, depression=18)
        ),
    }


def get_golden_hours(
    day: date,
    tz,
    lat: float,
    lon: float,
    duration: timedelta = timedelta(hours=1),
) -> dict[str, datetime]:
    """
    Return an approximate morning/evening golden hour window.

    This uses sunrise and sunset with a configurable duration.
    """
    sunrise, sunset = get_sun_times(
        datetime.combine(day, datetime.min.time(), tzinfo=tz), tz, lat, lon
    )
    return {
        "morning_start": sunrise,
        "morning_end": sunrise + duration,
        "evening_start": sunset - duration,
        "evening_end": sunset,
    }


def _iter_dates(start: date, end: date) -> Iterable[date]:
    """Yield dates from start to end inclusive."""
    current = start
    while current <= end:
        yield current
        current += timedelta(days=1)


def shift_day(day: date, days: int = 1) -> date:
    """Return a date shifted by the given number of days."""
    return day + timedelta(days=days)


def get_sun_times_for_dates(
    start: date,
    end: date,
    tz,
    lat: float,
    lon: float,
) -> list[dict[str, datetime | date]]:
    """Return sunrise/sunset for a date range (inclusive)."""
    results: list[dict[str, datetime | date]] = []
    for day in _iter_dates(start, end):
        sunrise, sunset = get_sun_times(
            datetime.combine(day, datetime.min.time(), tzinfo=tz),
            tz,
            lat,
            lon,
        )
        results.append({"date": day, "sunrise": sunrise, "sunset": sunset})
    return results


def sun_times_offset(
    now: datetime,
    days: int,
    tz,
    lat: float,
    lon: float,
) -> tuple[datetime, datetime]:
    """Return sunrise and sunset for a day offset from the given timestamp."""
    target_day = shift_day(now.date(), days=days)
    return get_sun_times(
        datetime.combine(target_day, datetime.min.time(), tzinfo=tz),
        tz,
        lat,
        lon,
    )


def sun_events_for_next_day(now: datetime, tz, lat: float, lon: float):
    """Return sun events for the next day relative to the given timestamp."""
    target_day = shift_day(now.date(), days=1)
    return get_sun_events(target_day, tz, lat, lon)


def sun_events_for_previous_day(now: datetime, tz, lat: float, lon: float):
    """Return sun events for the previous day relative to the given timestamp."""
    target_day = shift_day(now.date(), days=-1)
    return get_sun_events(target_day, tz, lat, lon)


def next_sunrise(now: datetime, tz, lat: float, lon: float) -> datetime:
    """Return the next sunrise after the provided timestamp."""
    sunrise, sunset = get_sun_times(now, tz, lat, lon)
    if now <= sunrise:
        return sunrise
    next_day = now.date() + timedelta(days=1)
    return get_sun_times(
        datetime.combine(next_day, datetime.min.time(), tzinfo=tz),
        tz,
        lat,
        lon,
    )[0]


def next_sunset(now: datetime, tz, lat: float, lon: float) -> datetime:
    """Return the next sunset after the provided timestamp."""
    sunrise, sunset = get_sun_times(now, tz, lat, lon)
    if now <= sunset:
        return sunset
    next_day = now.date() + timedelta(days=1)
    return get_sun_times(
        datetime.combine(next_day, datetime.min.time(), tzinfo=tz),
        tz,
        lat,
        lon,
    )[1]
