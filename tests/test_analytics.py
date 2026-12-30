
import json

from modules.analytics import (
    create_analytics_record,
    save_analytics_record,
    update_pin_metrics,
)


def test_creates_analytics_record():
    record = create_analytics_record(
        title="Creative Home Decor",
        category="home decor",
    )

    assert record["title"] == "Creative Home Decor"
    assert record["category"] == "home decor"
    assert record["impressions"] == 0
    assert record["saves"] == 0
    assert record["outbound_clicks"] == 0


def test_saves_analytics_record(tmp_path):
    record = create_analytics_record(
        title="Creative Home Decor",
        category="home decor",
    )

    path = save_analytics_record(record, tmp_path)

    assert path.exists()

    data = json.loads(path.read_text(encoding="utf-8"))
    assert len(data) == 1
    assert data[0]["title"] == "Creative Home Decor"


def test_updates_pin_metrics(tmp_path):
    record = create_analytics_record(
        title="Creative Home Decor",
        category="home decor",
    )
    save_analytics_record(record, tmp_path)

    updated = update_pin_metrics(
        title="Creative Home Decor",
        analytics_dir=tmp_path,
        impressions=200,
        saves=35,
        outbound_clicks=15,
    )

    assert updated is True

    data = json.loads(
        (tmp_path / "pin_analytics.json").read_text()
    )

    assert data[0]["impressions"] == 200
    assert data[0]["saves"] == 35
    assert data[0]["outbound_clicks"] == 15


def test_returns_false_for_unknown_pin(tmp_path):
    result = update_pin_metrics(
        title="Unknown Pin",
        analytics_dir=tmp_path,
        impressions=10,
        saves=2,
        outbound_clicks=1,
    )

    assert result is False


def test_negative_metrics_are_clamped_to_zero(tmp_path):
    record = create_analytics_record(
        title="Test Pin",
        category="gadgets",
    )
    save_analytics_record(record, tmp_path)

    update_pin_metrics(
        title="Test Pin",
        analytics_dir=tmp_path,
        impressions=-1,
        saves=-2,
        outbound_clicks=-3,
    )

    data = json.loads(
        (tmp_path / "pin_analytics.json").read_text()
    )

    assert data[0]["impressions"] == 0
    assert data[0]["saves"] == 0
    assert data[0]["outbound_clicks"] == 0
    
