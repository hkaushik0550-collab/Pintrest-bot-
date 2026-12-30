
import logging

from config.settings import settings

logger = logging.getLogger("DECOR.AffiliateManager")


def affiliate_is_enabled() -> bool:
    """Check whether affiliate functionality is enabled."""

    return settings.affiliate_enabled


def create_product_reference(
    product_name: str,
    product_url: str = "",
) -> dict:
    """Create a neutral product reference without affiliate tracking."""

    if not product_name.strip():
        raise ValueError("Product name cannot be empty.")

    return {
        "product_name": product_name.strip(),
        "product_url": product_url.strip(),
        "affiliate_link": None,
        "status": "non_affiliate_reference",
    }


def create_affiliate_link(
    product_url: str,
) -> None:
    """
    Affiliate link generation is intentionally unavailable.

    Enablement and any affiliate agreement require appropriate
    adult authorization and compliance checks.
    """

    logger.warning(
        "Affiliate link generation is not available."
    )

    raise RuntimeError(
        "Affiliate functionality is inactive. "
        "Do not generate or use affiliate links."
    )
  
