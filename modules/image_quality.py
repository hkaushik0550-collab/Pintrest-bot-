
from pathlib import Path
from PIL import Image


MIN_WIDTH = 600
MIN_HEIGHT = 900
MAX_FILE_SIZE_MB = 10

SUPPORTED_FORMATS = {
    "JPEG",
    "PNG",
    "WEBP",
}


def check_image_quality(image_path: str | Path) -> dict:
    """Validate image dimensions, format and file size."""

    path = Path(image_path)

    result = {
        "valid": False,
        "file": path.name,
        "errors": [],
        "width": None,
        "height": None,
        "format": None,
        "size_mb": None,
    }

    if not path.exists():
        result["errors"].append("Image file does not exist.")
        return result

    size_mb = path.stat().st_size / (1024 * 1024)
    result["size_mb"] = round(size_mb, 2)

    if size_mb > MAX_FILE_SIZE_MB:
        result["errors"].append("Image file is too large.")

    try:
        with Image.open(path) as image:
            result["width"], result["height"] = image.size
            result["format"] = image.format

            if image.format not in SUPPORTED_FORMATS:
                result["errors"].append(
                    "Unsupported image format."
                )

            if image.width < MIN_WIDTH:
                result["errors"].append(
                    "Image width is too small."
                )

            if image.height < MIN_HEIGHT:
                result["errors"].append(
                    "Image height is too small."
                )

            if image.width >= image.height:
                result["errors"].append(
                    "Image must be in portrait orientation."
                )

            image.verify()

    except Exception as exc:
        result["errors"].append(
            f"Image could not be verified: {exc}"
        )

    result["valid"] = len(result["errors"]) == 0

    return result
  
