import os
import json
import base64
import urllib.parse
import requests
from google import genai
from google.genai import types

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
PINTEREST_ACCESS_TOKEN = os.environ["PINTEREST_ACCESS_TOKEN"]
PINTEREST_BOARD_ID = os.environ["PINTEREST_BOARD_ID"]
AMAZON_TAG = os.environ.get("AMAZON_TAG", "")

PINTEREST_BASE_URL = "https://" + "api-sandbox" + ".pinterest" + ".com/v5"

client = genai.Client(api_key=GEMINI_API_KEY)

def generate_pin_content():
    prompt = """
    Create one engaging Pinterest pin idea for a home decor brand called DECOR.
    Focus on a viral, aesthetic home decor product find.
    Return ONLY valid JSON with these exact keys:
    {
      "title": "Catchy Pinterest title (max 90 chars)",
      "description": "Helpful, keyword-rich Pinterest description ending with #ad #homedecor #amazonfinds (max 450 chars)",
      "alt_text": "Brief visual description of the image for accessibility (max 200 chars)",
      "search_query": "2 to 4 word Amazon search keyword for this exact decor item",
      "image_prompt": "Detailed photorealistic interior design photo for Pinterest, no text overlays"
    }
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    return json.loads(response.text)

def build_amazon_affiliate_link(search_query):
    encoded_query = urllib.parse.quote_plus(search_query)
    base = "https://" + "www.amazon" + ".in/s"
    if AMAZON_TAG:
        return f"{base}?k={encoded_query}&tag={AMAZON_TAG}"
    return f"{base}?k={encoded_query}"

def generate_pin_image(image_prompt):
    response = client.models.generate_content(
        model="gemini-3.1-flash-lite-image",
        contents=image_prompt,
        config=types.GenerateContentConfig(
            response_modalities=["IMAGE"],
            image_config=types.ImageConfig(aspect_ratio="2:3")
        )
    )
    for part in response.parts:
        if part.inline_data:
            return base64.b64encode(part.inline_data.data).decode("utf-8")
    raise RuntimeError("No image returned by Gemini.")

def create_pinterest_pin(pin_data, image_b64, affiliate_link):
    headers = {
        "Authorization": f"Bearer {PINTEREST_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "board_id": PINTEREST_BOARD_ID,
        "title": pin_data["title"][:100],
        "description": pin_data["description"][:500],
        "alt_text": pin_data["alt_text"][:500],
        "link": affiliate_link,
        "media_source": {
            "source_type": "image_base64",
            "content_type": "image/jpeg",
            "data": image_b64
        }
    }
    res = requests.post(f"{PINTEREST_BASE_URL}/pins", headers=headers, json=payload)
    res.raise_for_status()
    return res.json()

if __name__ == "__main__":
    print("Generating pin content with Gemini...")
    content = generate_pin_content()
    affiliate_url = build_amazon_affiliate_link(content["search_query"])
    print("Title:", content["title"])
    print("Affiliate Link:", affiliate_url)

    print("Generating pin image...")
    img_b64 = generate_pin_image(content["image_prompt"])

    print("Posting to Pinterest...")
    result = create_pinterest_pin(content, img_b64, affiliate_url)
    print("Success! Pin ID:", result.get("id"))
