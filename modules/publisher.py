
import logging
import os

import requests

from config.settings import settings

logger = logging.getLogger("DECOR.Publisher")

PINTEREST_API_BASE = "https://api.pinterest.com/v5"


def publish_pin(
    title: str,
    description: str,
    board_id: str,
    image_url: str,
    alt_text: str = "",
) -> dict:
    """
    Publish a Pin using an approved Pinterest API connection.

    Requires an authorized access token and a publicly accessible
    image URL. Local image paths cannot be used as image_url.
    """

    if not settings.pinterest_publishing_enabled:
        return {
            "success": False,
            "status": "publishing_disabled",
            "message": "Pinterest publishing is currently disabled.",
        }

    token = settings.pinterest_access_token

    if not token:
        raise RuntimeError("Pinterest access token is missing.")

    if not board_id:
        raise ValueError("Pinterest board ID is missing.")

    if not image_url.startswith(("https://",)):
        raise ValueError(
            "A publicly accessible HTTPS image URL is required."
        )

    endpoint = f"{PINTEREST_API_BASE}/pins"

    payload = {
        "board_id": board_id,
        "title": title,
        "description": description,
        "alt_text": alt_text,
        "media_source": {
            "source_type": "image_url",
            "url": image_url,
        },
    }

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    response = requests.post(
        endpoint,
        headers=headers,
        json=payload,
        timeout=30,
    )

    if response.status_code not in (200, 201):
        logger.error(
            "Pinterest API returned %s: %s",
            response.status_code,
            response.text[:500],
        )

        return {
            "success": False,
            "status": "api_error",
            "http_status": response.status_code,
            "message": response.text[:500],
        }

    data = response.json()

    logger.info("Pinterest Pin created successfully.")

    return {
        "success": True,
        "status": "published",
        "pin_id": data.get("id"),
        "response": data,
    }
  
