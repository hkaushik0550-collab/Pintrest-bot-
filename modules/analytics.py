
import json
from datetime import datetime, timezone
from pathlib import Path


def create_analytics_record(
    title: str,
    category: str,
    status: str = "generated",
) -> dict:
    """Create an analytics record for a Pin."""

    return {
        "title": title,
        "category": category,
        "status": status,
        "impressions": 0,
        "saves": 0,
        "outbound_clicks": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


def save_analytics_record(
    record: dict,
    analytics_dir: str | Path,
) -> Path:
    """Save an analytics record."""

    directory = Path(analytics_dir)
    directory.mkdir(parents=True, exist_ok=True)

    filename = directory / "pin_analytics.json"

    records = []

    if filename.exists():
        try:
            records = json.loads(
                filename.read_text(encoding="utf-8")
            )
        except (json.JSONDecodeError, OSError):
            records = []

    records.append(record)

    filename.write_text(
        json.dumps(records, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    return filename


def update_pin_metrics(
    title: str,
    analytics_dir: str | Path,
    impressions: int,
    saves: int,
    outbound_clicks: int,
) -> bool:
    """Update metrics after receiving genuine analytics data."""

    filename = Path(analytics_dir) / "pin_analytics.json"

    if not filename.exists():
        return False

    records = json.loads(
        filename.read_text(encoding="utf-8")
    )

    for record in records:
        if record.get("title") == title:
            record["impressions"] = max(0, impressions)
            record["saves"] = max(0, saves)
            record["outbound_clicks"] = max(0, outbound_clicks)

            filename.write_text(
                json.dumps(records, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            return True

    return False
    
