
import json
import re
from datetime import datetime, timezone
from pathlib import Path


def create_archive_record(
    pin_data: dict,
    image_path: str | Path,
) -> dict:
    """Create a record containing Pin content and image details."""

    image_path = Path(image_path)

    if not image_path.exists():
        raise FileNotFoundError(image_path)

    return {
        "title": pin_data.get("title", "Untitled Pin"),
        "description": pin_data.get("description", ""),
        "keywords": pin_data.get("keywords", []),
        "alt_text": pin_data.get("alt_text", ""),
        "image_file": image_path.name,
        "image_path": str(image_path),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "publishing_status": "saved_not_published",
    }


def save_archive_record(
    record: dict,
    archive_dir: str | Path,
) -> Path:
    """Save Pin information as a JSON archive file."""

    archive_dir = Path(archive_dir)
    archive_dir.mkdir(parents=True, exist_ok=True)

    safe_title = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "_",
        record.get("title", "pin")
    ).strip("_")[:60] or "pin"

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    record_path = archive_dir / f"{safe_title}_{timestamp}.json"

    record_path.write_text(
        json.dumps(record, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    return record_path


def load_archive_record(
    record_path: str | Path,
) -> dict:
    """Read a saved Pin record."""

    path = Path(record_path)

    if not path.exists():
        raise FileNotFoundError(path)

    return json.loads(
        path.read_text(encoding="utf-8")
    )
  
