
import json
import logging

from google import genai
from google.genai import types

from config.settings import settings

logger = logging.getLogger("DECOR.IdeaGenerator")


def generate_ideas(
    research_items: list[dict],
    ideas_per_category: int = 3,
) -> list[dict]:
    """Generate original ideas based on permitted research."""

    settings.validate_generation()

    if not research_items:
        logger.warning("No research items were provided.")
        return []

    client = genai.Client(api_key=settings.gemini_api_key)

    results = []

    for category in settings.categories:
        category_items = [
            item for item in research_items
            if item.get("category") == category
        ]

        if not category_items:
            continue

        research_text = json.dumps(
            category_items[:10],
            ensure_ascii=False
        )

        prompt = f"""
You are an original Pinterest content idea strategist for DECOR.

Category: {category}

Use these public research headlines only as inspiration:
{research_text}

Create {ideas_per_category} distinct, original Pinterest ideas.

Rules:
- Do not copy article titles or descriptions.
- Do not invent product specifications or claims.
- Make ideas visually interesting and useful.
- Avoid repeating the same concept.
- Do not assume a product is available for purchase.
- Return valid JSON only.

Use this structure:

{{
  "ideas": [
    {{
      "idea_title": "Original idea title",
      "concept": "Explain the idea briefly",
      "visual_direction": "Describe the image concept",
      "category": "{category}"
    }}
  ]
}}
"""

        try:
            response = client.models.generate_content(
                model=settings.text_model,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                ),
            )

            if not response.text:
                logger.warning(
                    "Empty Gemini response for %s",
                    category
                )
                continue

            data = json.loads(response.text)
            ideas = data.get("ideas", [])

            for idea in ideas:
                if (
                    isinstance(idea, dict)
                    and idea.get("idea_title")
                    and idea.get("concept")
                ):
                    results.append(idea)

        except Exception:
            logger.exception(
                "Idea generation failed for %s",
                category
            )

    logger.info("Generated %s original ideas.", len(results))

    return results
    
