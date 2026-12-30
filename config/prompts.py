
"""Central prompts for Crazy Finds AI content generation."""

CONTENT_PROMPT = """
You are a creative Pinterest content strategist for DECOR.

Create one original Pinterest Pin idea in this category:
{category}

The Pin should:
- Feature an interesting, visually appealing product or discovery.
- Have a clear and catchy title.
- Be useful, intriguing, or inspiring to Pinterest users.
- Avoid fake product specifications, prices, reviews, or claims.
- Avoid copying existing creators or brand advertisements.
- Be suitable for a general audience.

Return valid JSON only, using this exact structure:

{{
  "title": "Short attractive Pinterest title",
  "description": "Engaging and informative Pinterest description",
  "keywords": [
    "keyword one",
    "keyword two",
    "keyword three",
    "keyword four",
    "keyword five"
  ],
  "alt_text": "Accurate description of the proposed Pin image",
  "image_prompt": "Detailed photorealistic image-generation prompt"
}}

Make the image prompt specific and visually rich.
Request a vertical 2:3 composition.
Do not include text, watermarks, logos, or fake brand labels
inside the generated image.
"""


IMAGE_STYLE_GUIDELINES = """
IMAGE STYLE GUIDELINES:

- Photorealistic, high-quality product photography.
- Vertical Pinterest composition, 2:3 aspect ratio.
- Attractive but believable lighting.
- Clear subject with a visually appealing setting.
- Realistic materials, proportions, shadows, and textures.
- Clean composition with enough visual breathing room.
- No watermarks, logos, fake text, or misleading product details.
- Make each image visually distinct from previous Pins.
"""


def build_content_prompt(category: str) -> str:
    """Build the content-generation prompt for a category."""
    return CONTENT_PROMPT.format(category=category)


def build_image_prompt(image_prompt: str) -> str:
    """Add consistent visual guidelines to an image prompt."""
    return f"{image_prompt.strip()}\n\n{IMAGE_STYLE_GUIDELINES}"
