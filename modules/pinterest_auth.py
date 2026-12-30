
import logging

from config.settings import settings

logger = logging.getLogger("DECOR.PinterestAuth")


def get_access_token() -> str:
    """Retrieve an approved Pinterest access token."""

    if not settings.pinterest_publishing_enabled:
        raise RuntimeError(
            "Pinterest publishing is disabled."
        )

    token = settings.pinterest_access_token

    if not token:
        raise RuntimeError(
            "Pinterest access token is not configured."
        )

    return token


def get_auth_headers() -> dict:
    """Build authentication headers for Pinterest API requests."""

    token = get_access_token()

    return {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }


def check_auth_configuration() -> dict:
    """Check whether Pinterest authentication is configured."""

    enabled = settings.pinterest_publishing_enabled
    token_available = bool(settings.pinterest_access_token)
    board_available = bool(settings.pinterest_board_id)

    return {
        "publishing_enabled": enabled,
        "token_available": token_available,
        "board_available": board_available,
        "ready": enabled and token_available and board_available,
    }
  
