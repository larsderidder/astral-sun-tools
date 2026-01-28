# astral-sun-tools

astral-sun-tools is a small, typed, pure-function convenience layer over Astral
for common scheduling queries (next sunrise/sunset, twilight windows, date ranges,
and day offsets) with well-defined edge-case handling.

What this is:
- A focused collection of helpers for scheduling and reporting.
- Pure functions that return plain datetimes and dictionaries.
- Safe twilight helpers that return None when an event does not occur.

What this is not:
- A full astronomy toolkit.
- A framework-specific integration package.

Requires `astral` at runtime.

## Install

Install from source:

```bash
git clone git@github.com:larsderidder/astral-sun-tools.git
cd astral-sun-tools
python -m venv .venv
. .venv/bin/activate
python -m pip install -U pip
python -m pip install .
```

## Usage

```python
from datetime import date, datetime, timezone
from astral_sun_tools import (
    get_golden_hours,
    get_sun_events,
    get_sun_times,
    get_sun_times_for_dates,
    get_twilight_times,
    is_daylight,
    next_sunrise,
    next_sunset,
    shift_day,
    sun_events_for_next_day,
    sun_events_for_previous_day,
    sun_times_offset,
)

now = datetime.now(timezone.utc)
sunrise, sunset = get_sun_times(now, timezone.utc, 52.37, 4.90)
daylight = is_daylight(now, timezone.utc, 52.37, 4.90)

events = get_sun_events(date.today(), timezone.utc, 52.37, 4.90)
twilight = get_twilight_times(date.today(), timezone.utc, 52.37, 4.90)
golden = get_golden_hours(date.today(), timezone.utc, 52.37, 4.90)

range_times = get_sun_times_for_dates(
    date(2024, 6, 1), date(2024, 6, 3), timezone.utc, 52.37, 4.90
)
next_up = next_sunrise(now, timezone.utc, 52.37, 4.90)
next_down = next_sunset(now, timezone.utc, 52.37, 4.90)
tomorrow = shift_day(date.today(), days=1)
offset_times = sun_times_offset(now, days=2, tz=timezone.utc, lat=52.37, lon=4.90)
tomorrow_events = sun_events_for_next_day(now, timezone.utc, 52.37, 4.90)
yesterday_events = sun_events_for_previous_day(now, timezone.utc, 52.37, 4.90)
```

## Development

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -U pip
python -m pip install -e ".[dev]"
pytest
```
