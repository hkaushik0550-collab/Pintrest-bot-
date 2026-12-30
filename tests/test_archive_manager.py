
import json

from modules.archive_manager import archive_pin


def test_archives_pin(tmp_path, monkeypatch):
    monkeypatch.setattr(
        "modules.archive_manager.settings.STORAGE_DIR",
        tmp_path,
    )

    pin = {
        "title": "Creative Home Decor",
        "description": "Simple ideas for your home.",
        "keywords": ["decor", "home"],
    }

    result = archive_pin(pin)

    assert result is not None
    assert result.exists()

    saved_data = json.loads(result.read_text(encoding="utf-8"))

    assert saved_data["title"] == pin["title"]
    assert saved_data["description"] == pin["description"]


def test_archive_creates_storage_directory(tmp_path, monkeypatch):
    storage_dir = tmp_path / "new_storage"

    monkeypatch.setattr(
        "modules.archive_manager.settings.STORAGE_DIR",
        storage_dir,
    )

    archive_pin({"title": "Test Pin"})

    assert storage_dir.exists()
  
