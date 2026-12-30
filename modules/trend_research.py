
import logging
import json
from datetime import datetime, timezone
from pathlib import Path

import feedparser

from config.settings import settings

logger = logging.getLogger("DECOR.TrendResearch")


# Public RSS sources. We will refine these sources as the project develops.
RSS_FEEDS = {
    "home decor": [
        "https://www.apartmenttherapy.com/main.rss",
        "https://www.architecturaldigest.com/feed/rss",
    ],
    "smart gadgets": [
        "https://www.theverge.com/rss/index.xml",
    ],
    "kitchen finds": [
        "https://www.seriouseats.com/feeds/all",
    ],
    "lifestyle products": [
        "https://www.lifehacker.com/rss",
    ],
    "unusual and interesting finds": [
        "https://www.mentalfloss.com/rss",
    ],
}


def collect_feed_items(category: str, limit: int = 10) -> list[dict]:
    """Collect recent public RSS feed headlines for a category."""

    feeds = RSS_FEEDS.get(category, [])
    collected = []

    for feed_url in feeds:
        try:
            feed = feedparser.parse(feed_url)

            if getattr(feed, "bozo", False):
                logger.warning("Feed parsing warning: %s", feed_url)

            for entry in feed.entries[:limit]:
                collected.append({
                    "category": category,
                    "title": entry.get("title", ""),
                    "summary": entry.get("summary", ""),
                    "url": entry.get("link", ""),
                    "published": entry.get("published", ""),
                    "source": feed.feed.get("title", feed_url),
                    "collected_at": datetime.now(
                        timezone.utc
                    ).isoformat(),
                })

        except Exception:
            logger.exception("Could not read feed: %s", feed_url)

    return collected[:limit]


def research_all_categories() -> list[dict]:
    """Collect research items across all configured categories."""

    all_items = []

    for category in settings.categories:
        items = collect_feed_items(category)
        all_items.extend(items)

        logger.info(
            "Collected %s items for %s",
            len(items),
            category
        )

    return all_items


def save_research(items: list[dict]) -> Path:
    """Save research results as a dated JSON file."""

    output_dir = settings.storage_dir / "ideas"
    output_dir.mkdir(parents=True, exist_ok=True)

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    output_path = output_dir / f"research_{today}.json"

    output_path.write_text(
        json.dumps(items, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    return output_path
    
