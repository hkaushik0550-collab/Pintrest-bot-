
import logging
import re
from pathlib import Path

from google import genai
from google.genai import types

from config.settings import settings
from config.prompts import build_image_prompt

logger = logging.getLogger(__name__)


def generate_pin_image(image_prompt: str) -> tuple[bytes, str, str]:
    """Generate one original vertical Pinterest image."""

    settings.validate_generation()

    client = genai.Client(api_key=settings.gemini_api_key)

    final_prompt = build_image_prompt(image_prompt)

    response = client.models.generate_content(
        model=settings.image_model,
        contents=final_prompt,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            image_config=types.ImageConfig(
                aspect_ratio="2:3"
            ),
        ),
    )

    for part in response.parts:
        if part.inline_data and part.inline_data.data:
            image_bytes = part.inline_data.data
            mime_type = part.inline_data.mime_type or "image/png"

            extensions = {
                "image/png": ".png",
                "image/jpeg": ".jpg",
                "image/webp": ".webp",
            }

            extension = extensions.get(mime_type)

            if not extension:
                raise ValueError(
                    f"Unsupported image format: {mime_type}"
                )

            logger.info("AI image generated successfully.")

            return image_bytes, mime_type, extension

    raise RuntimeError(
        "Gemini did not return an image. "
        "Check model availability and API quota."
    )


def save_generated_image(
    image_bytes: bytes,
    title: str,
    extension: str,
) -> Path:
    """Save a generated image in the local archive."""

    safe_title = re.sub(
        r"[^a-zA-Z0-9_-]+",
        "_",
        title
    ).strip("_")[:60]

    if not safe_title:
        safe_title = "generated_pin"

    output_dir = settings.storage_dir / "generated_pins"
    output_dir.mkdir(parents=True, exist_ok=True)

    from datetime import datetime, timezone

    timestamp = datetime.now(timezone.utc).strftime(
        "%Y%m%d_%H%M%S_%f"
    )

    image_path = output_dir / f"{safe_title}_{timestamp}{extension}"

    image_path.write_bytes(image_bytes)

    logger.info("Saved image: %s", image_path.name)

    return image_path
    
