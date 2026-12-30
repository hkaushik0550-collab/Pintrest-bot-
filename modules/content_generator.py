
import json
import logging
import re

from google import genai
from google.genai import types

from config.settings import settings
from config.prompts import build_content_prompt

logger = logging.getLogger(__name__)


def clean_json(text: str) -> str:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def generate_pin_content(category: str) -> dict:
    """Generate structured Pinterest content for one category."""

    settings.validate_generation()

    client = genai.Client(api_key=settings.gemini_api_key)

    prompt = build_content_prompt(category)

    response = client.models.generate_content(
        model=settings.text_model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json"
        ),
    )

    if not response.text:
        raise RuntimeError("Gemini returned an empty response.")

    try:
        data = json.loads(clean_json(response.text))
    except json.JSONDecodeError as exc:
        raise ValueError(
            "Gemini returned invalid JSON."
        ) from exc

    required_fields = [
        "title",
        "description",
        "keywords",
        "alt_text",
        "image_prompt",
    ]

    for field in required_fields:
        if field not in data or not data[field]:
            raise ValueError(
                f"Generated content is missing: {field}"
            )

    if not isinstance(data["keywords"], list):
        raise ValueError("Keywords must be a list.")

    if not all(isinstance(word, str) for word in data["keywords"]):
        raise ValueError("Every keyword must be text.")

    logger.info("Generated content for category: %s", category)

    return data
    
