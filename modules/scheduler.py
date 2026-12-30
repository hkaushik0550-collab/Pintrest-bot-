
import json
import random
from datetime import date, datetime, time, timedelta
from pathlib import Path


def generate_daily_schedule(
    pin_count: int = 5,
    start_hour: int = 8,
    end_hour: int = 22,
    schedule_date: date | None = None,
) -> list[dict]:
    """Generate varied publication times for one day."""

    if pin_count < 1:
        raise ValueError("pin_count must be at least 1.")

    if not 0 <= start_hour < end_hour <= 24:
        raise ValueError("Invalid scheduling hours.")

    schedule_date = schedule_date or date.today()

    start = datetime.combine(
        schedule_date,
        time(start_hour, 0)
    )

    end = datetime.combine(
        schedule_date,
        time(end_hour, 0)
    )

    total_minutes = int((end - start).total_seconds() // 60)

    if pin_count > total_minutes:
        raise ValueError("Too many Pins for the available time window.")

    selected_minutes = sorted(
        random.sample(range(total_minutes), pin_count)
    )

    schedule = []

    for index, minute in enumerate(selected_minutes, start=1):
        publish_time = start + timedelta(minutes=minute)

        schedule.append({
            "pin_number": index,
            "scheduled_at": publish_time.isoformat(),
            "status": "pending",
        })

    return schedule


def save_schedule(
    schedule: list[dict],
    output_path: str | Path,
) -> Path:
    """Save the generated schedule as JSON."""

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    path.write_text(
        json.dumps(schedule, indent=2),
        encoding="utf-8"
    )

    return path


def load_schedule(
    schedule_path: str | Path,
) -> list[dict]:
    """Load an existing schedule."""

    path = Path(schedule_path)

    if not path.exists():
        return []

    return json.loads(
        path.read_text(encoding="utf-8")
    )
  
