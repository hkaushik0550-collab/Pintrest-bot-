
import hashlib
import json
from pathlib import Path


def calculate_file_hash(image_path: str | Path) -> str:
    """Calculate a SHA-256 hash for an image."""

    path = Path(image_path)

    sha256 = hashlib.sha256()

    with path.open("rb") as image_file:
        for chunk in iter(
            lambda: image_file.read(1024 * 1024),
            b""
        ):
            sha256.update(chunk)

    return sha256.hexdigest()


def is_duplicate(
    image_path: str | Path,
    archive_dir: str | Path,
) -> bool:
    """Check whether identical image bytes already exist."""

    image_path = Path(image_path)
    archive_dir = Path(archive_dir)

    if not image_path.exists():
        raise FileNotFoundError(image_path)

    if not archive_dir.exists():
        return False

    new_hash = calculate_file_hash(image_path)

    for existing_image in archive_dir.rglob("*"):
        if not existing_image.is_file():
            continue

        if existing_image == image_path:
            continue

        if existing_image.suffix.lower() not in {
            ".png", ".jpg", ".jpeg", ".webp"
        }:
            continue

        try:
            if calculate_file_hash(existing_image) == new_hash:
                return True
        except OSError:
            continue

    return False


def save_duplicate_record(
    image_path: str | Path,
    records_file: str | Path,
) -> None:
    """Save an image hash in a persistent JSON record."""

    image_path = Path(image_path)
    records_file = Path(records_file)

    records_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    records = []

    if records_file.exists():
        try:
            records = json.loads(
                records_file.read_text(encoding="utf-8")
            )
        except json.JSONDecodeError:
            records = []

    image_hash = calculate_file_hash(image_path)

    if image_hash not in records:
        records.append(image_hash)

    records_file.write_text(
        json.dumps(records, indent=2),
        encoding="utf-8"
    )
    
