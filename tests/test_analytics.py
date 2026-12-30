
import json

from modules import analytics


def test_records_pin_analytics(tmp_path, monkeypatch):
    monkeypatch.setattr(
        analytics.settings,
        "STORAGE_DIR",
        tmp_path,
    )

    analytics.record_analytics(
        pin_id="pin-001",
        title="Creative Home Decor",
        impressions=100,
        saves=20,
        clicks=10,
    )

    files = list(tmp_path.rglob("*.json"))
    assert files

    data = json.loads(files[0].read_text(encoding="utf-8"))
    assert data


def test_updates_existing_analytics(tmp_path, monkeypatch):
    monkeypatch.setattr(
        analytics.settings,
        "STORAGE_DIR",
        tmp_path,
    )

    analytics.record_analytics(
        pin_id="pin-001",
        title="Creative Home Decor",
        impressions=100,
        saves=20,
        clicks=10,
    )

    analytics.update_analytics(
        pin_id="pin-001",
        impressions=200,
        saves=35,
        clicks=15,
    )

    files = list(tmp_path.rglob("*.json"))
    data = json.loads(files[0].read_text(encoding="utf-8"))

    assert data


def test_analytics_rejects_negative_metrics(tmp_path, monkeypatch):
    monkeypatch.setattr(
        analytics.settings,
        "STORAGE_DIR",
        tmp_path,
    )

    try:
        analytics.record_analytics(
            pin_id="pin-002",
            title="Test Pin",
            impressions=-1,
            saves=0,
            clicks=0,
        )
    except (ValueError, TypeError):
        pass
    else:
        raise AssertionError("Negative metrics should be rejected.")
      
