
import json
from types import SimpleNamespace

from modules import trend_research


def test_research_returns_items(monkeypatch, tmp_path):
    fake_entry = SimpleNamespace(
        title="Small Space Home Ideas",
        link="https://example.com/home-ideas",
        summary="Ideas for organising small spaces.",
        published="2026-12-30",
    )

    fake_feed = SimpleNamespace(
        entries=[fake_entry],
        bozo=False,
    )

    monkeypatch.setattr(
        trend_research.feedparser,
        "parse",
        lambda url: fake_feed,
    )

    monkeypatch.setattr(
        trend_research.settings,
        "STORAGE_DIR",
        tmp_path,
    )

    result = trend_research.research_trends()

    assert isinstance(result, list)
    assert len(result) > 0


def test_research_saves_json(monkeypatch, tmp_path):
    fake_feed = SimpleNamespace(
        entries=[
            SimpleNamespace(
                title="Kitchen Organisation",
                link="https://example.com/kitchen",
                summary="Kitchen inspiration.",
                published="2026-12-30",
            )
        ],
        bozo=False,
    )

    monkeypatch.setattr(
        trend_research.feedparser,
        "parse",
        lambda url: fake_feed,
    )

    monkeypatch.setattr(
        trend_research.settings,
        "STORAGE_DIR",
        tmp_path,
    )

    trend_research.research_trends()

    saved_files = list(tmp_path.rglob("*.json"))
    assert saved_files

    data = json.loads(saved_files[0].read_text(encoding="utf-8"))
    assert isinstance(data, list)
  
