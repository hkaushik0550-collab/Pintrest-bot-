
import logging
from datetime import date
from pathlib import Path

from config.settings import settings

from modules.content_generator import generate_pin_content
from modules.image_generator import (
    generate_pin_image,
    save_generated_image,
)
from modules.image_quality import check_image_quality
from modules.duplicate_checker import (
    is_duplicate,
    save_duplicate_record,
)
from modules.scheduler import (
    generate_daily_schedule,
    save_schedule,
)
from modules.archive_manager import (
    create_archive_record,
    save_archive_record,
)
from modules.logger import setup_logger
from modules.trend_research import (
    research_all_categories,
    save_research,
)
from modules.idea_generator import generate_ideas
from modules.analytics import (
    create_analytics_record,
    save_analytics_record,
)


logger = setup_logger("CrazyFindsAI")


def get_project_paths():
    """Return all project storage directories."""

    root = settings.storage_dir

    return {
        "root": root,
        "images": root / "generated_pins",
        "archive": root / "archive",
        "ideas": root / "ideas",
        "scheduled": root / "scheduled",
        "analytics": root / "analytics",
        "duplicates": root / "duplicates",
    }


def research_content():
    """Research trends and generate original content ideas."""

    logger.info("Starting trend research.")

    try:
        research_items = research_all_categories()

        save_research(research_items)

        logger.info(
            "Collected %s research items.",
            len(research_items),
        )

    except Exception:
        logger.exception("Trend research failed.")
        research_items = []

    try:
        ideas = generate_ideas(research_items)

        logger.info(
            "Generated %s original ideas.",
            len(ideas),
        )

    except Exception:
        logger.exception("Idea generation failed.")
        ideas = []

    return ideas


def find_idea(ideas, category, used_ideas):
    """Find an unused idea matching the selected category."""

    for idea in ideas:
        if (
            idea.get("category") == category
            and idea.get("idea_title") not in used_ideas
        ):
            return idea

    return None


def generate_one_pin(
    category,
    idea,
    paths,
):
    """Generate, validate and archive one Pinterest Pin."""

    logger.info("Generating Pin for category: %s", category)

    content = generate_pin_content(category)

    # Add original idea context to the image prompt.
    if idea:
        visual_context = (
            f"\nOriginal content idea: {idea['idea_title']}"
            f"\nConcept: {idea['concept']}"
            f"\nVisual direction: {idea.get('visual_direction', '')}"
        )

        content["image_prompt"] += visual_context

    image_bytes, mime_type, extension = generate_pin_image(
        content["image_prompt"]
    )

    image_path = save_generated_image(
        image_bytes,
        content["title"],
        extension,
    )

    # Validate generated image.
    quality = check_image_quality(image_path)

    if not quality["valid"]:
        logger.warning(
            "Image failed quality checks: %s",
            quality["errors"],
        )

        status = "rejected_quality"

    else:
        # Check exact image duplicates.
        duplicate = is_duplicate(
            image_path,
            paths["images"],
        )

        if duplicate:
            logger.warning(
                "Duplicate image detected: %s",
                content["title"],
            )
            status = "duplicate_not_scheduled"

        else:
            status = "saved_not_published"

            save_duplicate_record(
                image_path,
                paths["duplicates"] / "image_hashes.json",
            )

    # Save the content and image details even if validation fails.
    archive_record = create_archive_record(
        content,
        image_path,
    )

    archive_record["publishing_status"] = status
    archive_record["image_mime_type"] = mime_type
    archive_record["image_quality"] = quality

    archive_path = save_archive_record(
        archive_record,
        paths["archive"],
    )

    # Record analytics.
    analytics_record = create_analytics_record(
        title=content["title"],
        category=category,
        status=status,
    )

    save_analytics_record(
        analytics_record,
        paths["analytics"],
    )

    logger.info(
        "Pin archived: %s",
        archive_path.name,
    )

    return {
        "title": content["title"],
        "category": category,
        "image_path": str(image_path),
        "archive_path": str(archive_path),
        "status": status,
        "quality": quality,
    }


def run_daily_generation():
    """Run the complete daily Pin generation workflow."""

    paths = get_project_paths()

    for directory in paths.values():
        directory.mkdir(parents=True, exist_ok=True)

    categories = list(settings.categories)

    if not categories:
        raise RuntimeError(
            "No content categories are configured."
        )

    pin_count = int(
        getattr(settings, "daily_pin_count", 5)
    )

    if pin_count < 1:
        raise ValueError(
            "Daily Pin count must be at least one."
        )

    logger.info("=" * 50)
    logger.info("CRAZY FINDS AI - DAILY GENERATION")
    logger.info("Target Pins: %s", pin_count)
    logger.info("=" * 50)

    ideas = research_content()

    used_ideas = set()
    successful_pins = []
    failed_pins = []

    # Generate Pins across configured categories.
    for index in range(pin_count):

        category = categories[index % len(categories)]

        idea = find_idea(
            ideas,
            category,
            used_ideas,
        )

        if idea:
            used_ideas.add(idea["idea_title"])

        try:
            result = generate_one_pin(
                category,
                idea,
                paths,
            )

            if result["status"] == "saved_not_published":
                successful_pins.append(result)

            else:
                logger.warning(
                    "Pin was archived but not scheduled: %s",
                    result["title"],
                )

        except Exception as exc:
            logger.exception(
                "Pin generation failed for slot %s.",
                index + 1,
            )

            failed_pins.append({
                "pin_number": index + 1,
                "category": category,
                "error": str(exc),
            })

    # Schedule only valid, unique Pins.
    if successful_pins:

        today = date.today()

        schedule = generate_daily_schedule(
            pin_count=len(successful_pins),
            schedule_date=today,
        )

        for item, pin in zip(schedule, successful_pins):
            item["title"] = pin["title"]
            item["category"] = pin["category"]
            item["image_path"] = pin["image_path"]
            item["status"] = "pending"

        schedule_path = paths["scheduled"] / (
            f"schedule_{today.isoformat()}.json"
        )

        save_schedule(
            schedule,
            schedule_path,
        )

        logger.info(
            "Saved schedule: %s",
            schedule_path,
        )

    else:
        schedule = []

        logger.warning(
            "No valid unique Pins available for scheduling."
        )

    summary = {
        "date": date.today().isoformat(),
        "target_pins": pin_count,
        "generated_and_archived": (
            len(successful_pins)
            + sum(
                1 for pin in failed_pins
                if pin.get("error")
            )
        ),
        "scheduled_pins": len(schedule),
        "failed_pins": len(failed_pins),
        "successful_pins": successful_pins,
        "failures": failed_pins,
    }

    logger.info("=" * 50)
    logger.info("DAILY GENERATION FINISHED")
    logger.info("Scheduled Pins: %s", len(schedule))
    logger.info("Failed slots: %s", len(failed_pins))
    logger.info("=" * 50)

    return summary


if __name__ == "__main__":

    try:
        result = run_daily_generation()

        print("\nCRAZY FINDS AI SUMMARY")
        print("----------------------")
        print("Target:", result["target_pins"])
        print("Scheduled:", result["scheduled_pins"])
        print("Failed:", result["failed_pins"])

    except Exception:
        logger.exception(
            "Daily generation workflow failed."
        )
        raise
        
