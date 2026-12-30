
import os
import json
import re
import logging
from datetime import datetime, timezone
from pathlib import Path

from google import genai
from google.genai import types

# ==========================================
# CRAZY FINDS AI — MAIN CONTENT GENERATOR
# ==========================================

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "storage" / "generated_pins"

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

TEXT_MODEL = os.getenv("GEMINI_TEXT_MODEL", "gemini-2.5-flash")
IMAGE_MODEL = os.getenv(
    "GEMINI_IMAGE_MODEL",
    "gemini-3.1-flash-lite-image"
)

DAILY_PIN_COUNT = 5

CATEGORIES = [
    "home decor",
    "smart gadgets",
    "kitchen finds",
    "lifestyle products",
    "unusual and interesting finds"
]

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger("CrazyFindsAI")


def get_client():
    """Create Gemini client only when content generation is requested."""

    if not GEMINI_API_KEY:
        raise RuntimeError(
            "GEMINI_API_KEY is missing. "
            "Add it to your environment or GitHub Secrets."
        )

    return genai.Client(api_key=GEMINI_API_KEY)


def clean_json(text):
    """Remove optional Markdown JSON fences."""

    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    return text


def generate_pin_content(client, category):
    """Generate Pinterest-ready content for one category."""

    prompt = f"""
You are the creative content engine for Crazy Finds AI,
a brand discovering interesting products and visual ideas.

Create ONE original Pinterest Pin idea.

Category: {category}

Requirements:
- Discover an interesting and believable product concept.
- Do not invent product specifications or factual claims.
- Make the idea visually attractive and useful.
- Use natural, engaging English.
- Avoid misleading clickbait.
- Do not include affiliate links.
- Do not include fake discounts, prices or ratings.
- Create a detailed photorealistic image prompt.
- Image must contain no text, logos or watermarks.

Return ONLY valid JSON with these keys:

{{
  "category": "Category name",
  "idea": "Short description of the idea",
  "title": "Pinterest title, maximum 100 characters",
  "description": "Engaging description, maximum 500 characters",
  "keywords": ["keyword1", "keyword2", "keyword3"],
  "alt_text": "Accessible image description",
  "image_prompt": "Detailed photorealistic vertical image prompt"
}}
"""

    response = client.models.generate_content(
        model=TEXT_MODEL,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        )
    )

    if not response.text:
        raise RuntimeError("Gemini returned empty content.")

    data = json.loads(clean_json(response.text))

    required = [
        "category",
        "idea",
        "title",
        "description",
        "keywords",
        "alt_text",
        "image_prompt"
    ]

    for key in required:
        if key not in data:
            raise ValueError(f"Missing generated field: {key}")

    data["title"] = str(data["title"])[:100]
    data["description"] = str(data["description"])[:500]
    data["alt_text"] = str(data["alt_text"])[:500]

    if not isinstance(data["keywords"], list):
        raise ValueError("Keywords must be a list.")

    data["keywords"] = [
        str(word)[:60]
        for word in data["keywords"][:15]
    ]

    return data


def generate_pin_image(client, image_prompt):
    """Generate an original vertical Pinterest image."""

    response = client.models.generate_content(
        model=IMAGE_MODEL,
        contents=(
            image_prompt
            + "\nCreate a high-quality photorealistic vertical "
              "Pinterest image in a 2:3 aspect ratio."
        ),
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            image_config=types.ImageConfig(
                aspect_ratio="2:3"
            )
        )
    )

    for part in response.parts:
        if part.inline_data and part.inline_data.data:
            image_bytes = part.inline_data.data
            mime_type = (
                part.inline_data.mime_type or "image/png"
            )

            extensions = {
                "image/png": ".png",
                "image/jpeg": ".jpg",
                "image/webp": ".webp"
            }

            extension = extensions.get(mime_type)

            if not extension:
                raise ValueError(
                    f"Unsupported image format: {mime_type}"
                )

            return image_bytes, mime_type, extension

    raise RuntimeError("Gemini did not return an image.")


def save_pin(pin_data, image_bytes, extension, mime_type):
    """Save generated image and its metadata."""

    now = datetime.now(timezone.utc)

    day_folder = OUTPUT_DIR / now.strftime("%Y-%m-%d")
    day_folder.mkdir(parents=True, exist_ok=True)

    safe_title = re.sub(
        r"[^a-zA-Z0-9]+",
        "-",
        pin_data["title"].lower()
    ).strip("-")[:45]

    filename = f"{safe_title or 'pin'}_{now.strftime('%H%M%S%f')}"

    image_path = day_folder / f"{filename}{extension}"
    json_path = day_folder / f"{filename}.json"

    image_path.write_bytes(image_bytes)

    pin_data["image_file"] = image_path.name
    pin_data["image_mime_type"] = mime_type
    pin_data["created_at"] = now.isoformat()
    pin_data["publishing_status"] = "saved_not_published"

    json_path.write_text(
        json.dumps(pin_data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    return image_path, json_path


def generate_one_pin(client, category):
    """Generate and archive one complete Pin."""

    logger.info("Generating category: %s", category)

    content = generate_pin_content(client, category)

    image_bytes, mime_type, extension = generate_pin_image(
        client,
        content["image_prompt"]
    )

    image_path, json_path = save_pin(
        content,
        image_bytes,
        extension,
        mime_type
    )

    logger.info("Saved image: %s", image_path)
    logger.info("Saved metadata: %s", json_path)

    return content


def main():
    logger.info("Starting Crazy Finds AI.")

    client = get_client()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    successful = 0
    failed = 0

    for index, category in enumerate(CATEGORIES[:DAILY_PIN_COUNT], start=1):

        logger.info(
            "Processing Pin %s of %s",
            index,
            DAILY_PIN_COUNT
        )

        try:
            content = generate_one_pin(client, category)

            successful += 1

            logger.info("Generated: %s", content["title"])

        except Exception:
            failed += 1
            logger.exception(
                "Pin generation failed for category: %s",
                category
            )

            continue

    logger.info("================================")
    logger.info("CRAZY FINDS AI RUN COMPLETED")
    logger.info("Successful Pins: %s", successful)
    logger.info("Failed Pins: %s", failed)
    logger.info("Pinterest publishing: DISABLED")
    logger.info("Affiliate module: INACTIVE")
    logger.info("================================")


if __name__ == "__main__":
    main()
