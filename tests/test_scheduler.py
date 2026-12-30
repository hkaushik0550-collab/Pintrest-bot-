
from datetime import date, datetime

import pytest

from modules.scheduler import (
    generate_daily_schedule,
    save_schedule,
    load_schedule,
)


def test_generates_five_unique_times():
    schedule = generate_daily_schedule(
        pin_count=5,
        schedule_date=date(2026, 12, 30),
    )

    assert len(schedule) == 5

    times = [
        datetime.fromisoformat(item["scheduled_at"])
        for item in schedule
    ]

    assert times == sorted(times)
    assert len(set(times)) == 5

    for scheduled_time in times:
        assert scheduled_time.date() == date(2026, 12, 30)
        assert 8 <= scheduled_time.hour < 22


def test_schedule_has_pending_status():
    schedule = generate_daily_schedule(pin_count=3)

    for item in schedule:
        assert item["status"] == "pending"


def test_rejects_zero_pin_count():
    with pytest.raises(ValueError):
        generate_daily_schedule(pin_count=0)


def test_rejects_invalid_hours():
    with pytest.raises(ValueError):
        generate_daily_schedule(
            pin_count=5,
            start_hour=22,
            end_hour=8,
        )


def test_save_and_load_schedule(tmp_path):
    schedule = generate_daily_schedule(pin_count=5)

    file_path = tmp_path / "schedule.json"

    save_schedule(schedule, file_path)
    loaded_schedule = load_schedule(file_path)

    assert loaded_schedule == schedule


def test_missing_schedule_returns_empty_list(tmp_path):
    file_path = tmp_path / "missing.json"

    assert load_schedule(file_path) == []
    
