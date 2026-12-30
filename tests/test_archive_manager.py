
import pytest

from modules.archive_manager import (
    create_archive_record,
    save_archive_record,
    load_archive_record,
)


def test_creates_archive_record(tmp_path):
    image = tmp_path / "pin.jpg"
    image.write_bytes(b"test image")

    pin_data = {
        "title": "Creative Home Decor",
        "description": "Ideas for your home.",
        "keywords": ["decor", "home"],
        "alt_text": "A decorated living room.",
    }

    record = create_archive_record(pin_data, image)

    assert record["title"] == pin_data["title"]
    assert record["description"] == pin_data["description"]
    assert record["keywords"] == pin_data["keywords"]
    assert record["image_file"] == "pin.jpg"
    assert record["publishing_status"] == "saved_not_published"


def test_rejects_missing_image(tmp_path):
    with pytest.raises(FileNotFoundError):
        create_archive_record(
            {"title": "Test Pin"},
            tmp_path / "missing.jpg",
        )


def test_saves_and_loads_archive_record(tmp_path):
    image = tmp_path / "pin.jpg"
    image.write_bytes(b"test image")

    record = create_archive_record(
        {"title": "Creative Decor"},
        image,
    )

    archive_path = save_archive_record(record, tmp_path / "archive")
    loaded = load_archive_record(archive_path)

    assert archive_path.exists()
    assert loaded["title"] == "Creative Decor"
    assert loaded["image_file"] == "pin.jpg"


def test_creates_archive_directory(tmp_path):
    archive_dir = tmp_path / "new_archive"

    image = tmp_path / "pin.jpg"
    image.write_bytes(b"test image")

    record = create_archive_record({"title": "Test"}, image)
    save_archive_record(record, archive_dir)

    assert archive_dir.exists()
    
