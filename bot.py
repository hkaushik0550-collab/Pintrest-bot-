import os
import json
import base64
import requests
from google import genai
from google.genai import types

GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
PINTEREST_ACCESS_TOKEN = os.environ["PINTEREST_ACCESS_TOKEN"]
PINTEREST_BOARD_ID = os.environ["PINTEREST_BOARD_ID"]

PINTEREST_BASE_URL = "https://" + "api-sandbox" + ".pinterest" + ".com/v5"


client = genai.Client(api_key=GEMINI_API_KEY)

def generate_pin_content():
    prompt = """
    Create one engaging Pinterest pin idea for a home decor brand called DECOR.
    Alternate between educational home decor tips and curated product recommendations.
    Return ONLY valid JSON with these exact keys:
    {
      "title": "Catchy Pinterest title (max 90 chars)",
      "description": "Helpful, keyword-rich Pinterest description with 3-5 hashtags (max 450 chars)",
      "image_prompt": "Detailed photorealistic interior design prompt for a vertical 2:3 Pinterest photo, no text overlays"
    }
    """
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(response_mime_type="application/json")
    )
    return json.loads(response.text)

def generate_pin_image(image_prompt):
    result = client.models.generate_images(
        model="imagen-3.0-generate-002",
        prompt=image_prompt,
        config=types.GenerateImagesConfig(
            number_of_images=1,
            aspect_ratio="3:4",
            output_mime_type="image/jpeg"
        )
    )
    image_bytes = result.generated_images[0].image.image_bytes
    return base64.b64encode(image_bytes).decode("utf-8")

def create_pinterest_pin(pin_data, image_b64):
    headers = {
        "Authorization": f"Bearer {PINTEREST_ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "board_id": PINTEREST_BOARD_ID,
        "title": pin_data["title"][:100],
        "description": pin_data["description"][:500],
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
    print("Title:", content["title"])

    print("Generating pin image...")
    img_b64 = generate_pin_image(content["image_prompt"])

    print("Posting to Pinterest...")
    result = create_pinterest_pin(content, img_b64)
    print("Success! Pin ID:", result.get("id"))
  
