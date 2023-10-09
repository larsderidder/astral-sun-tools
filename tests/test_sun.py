from datetime import date, datetime, timezone

from astral_sun_tools import (
    get_golden_hours,
    get_sun_events,
    get_sun_times,
    get_sun_times_for_dates,
    get_twilight_times,
    is_daylight,
    minutes_since_noon,
    next_sunrise,
    next_sunset,
    shift_day,
    sun_events_for_next_day,
    sun_events_for_previous_day,
    sun_times_offset,
)


def test_minutes_since_noon():
    now = datetime(2024, 1, 1, 12, 30, tzinfo=timezone.utc)
    assert minutes_since_noon(now) == 30


def test_get_sun_times_returns_datetimes():
    now = datetime(2024, 6, 1, 12, 0, tzinfo=timezone.utc)
    sunrise, sunset = get_sun_times(now, timezone.utc, 52.37, 4.90)
    assert sunrise < sunset


def test_is_daylight():
    now = datetime(2024, 6, 1, 12, 0, tzinfo=timezone.utc)
    assert is_daylight(now, timezone.utc, 52.37, 4.90) is True


def test_get_sun_events_has_expected_keys():
    events = get_sun_events(date(2024, 6, 1), timezone.utc, 52.37, 4.90)
    assert events["sunrise"] < events["sunset"]
    assert "noon" in events


def test_get_twilight_times():
    twilight = get_twilight_times(date(2024, 6, 1), timezone.utc, 52.37, 4.90)
    assert twilight["civil_dawn"] < twilight["civil_dusk"]
    assert twilight["nautical_dawn"] < twilight["nautical_dusk"]
    if twilight["astronomical_dawn"] is not None:
        assert twilight["astronomical_dawn"] < twilight["astronomical_dusk"]


def test_get_golden_hours():
    golden = get_golden_hours(date(2024, 6, 1), timezone.utc, 52.37, 4.90)
    assert golden["morning_end"] > golden["morning_start"]
    assert golden["evening_end"] > golden["evening_start"]


def test_get_sun_times_for_dates():
    results = get_sun_times_for_dates(
        date(2024, 6, 1), date(2024, 6, 3), timezone.utc, 52.37, 4.90
    )
    assert len(results) == 3
    assert results[0]["date"] == date(2024, 6, 1)


def test_next_sunrise_sunset():
    now = datetime(2024, 6, 1, 12, 0, tzinfo=timezone.utc)
    assert next_sunrise(now, timezone.utc, 52.37, 4.90) > now
    assert next_sunset(now, timezone.utc, 52.37, 4.90) > now


def test_shift_day():
    assert shift_day(date(2024, 1, 1), days=1) == date(2024, 1, 2)


def test_sun_times_offset():
    now = datetime(2024, 6, 1, 12, 0, tzinfo=timezone.utc)
    sunrise, sunset = sun_times_offset(now, days=1, tz=timezone.utc, lat=52.37, lon=4.90)
    assert sunrise < sunset


def test_sun_events_for_next_previous_day():
    now = datetime(2024, 6, 1, 12, 0, tzinfo=timezone.utc)
    next_events = sun_events_for_next_day(now, timezone.utc, 52.37, 4.90)
    prev_events = sun_events_for_previous_day(now, timezone.utc, 52.37, 4.90)
    assert next_events["sunrise"] < next_events["sunset"]
    assert prev_events["sunrise"] < prev_events["sunset"]
