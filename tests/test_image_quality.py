
from PIL import Image

from modules.image_quality import check_image_quality


def test_valid_portrait_image(tmp_path):
    image_path = tmp_path / "valid_pin.png"

    image = Image.new("RGB", (1000, 1500), "white")
    image.save(image_path)

    result = check_image_quality(image_path)

    assert result["valid"] is True
    assert result["width"] == 1000
    assert result["height"] == 1500
    assert result["format"] == "PNG"


def test_reject_landscape_image(tmp_path):
    image_path = tmp_path / "landscape.png"

    image = Image.new("RGB", (1500, 1000), "white")
    image.save(image_path)

    result = check_image_quality(image_path)

    assert result["valid"] is False
    assert any(
        "portrait" in error.lower()
        for error in result["errors"]
    )


def test_reject_missing_image(tmp_path):
    image_path = tmp_path / "missing.png"

    result = check_image_quality(image_path)

    assert result["valid"] is False
    assert result["errors"]


def test_reject_small_image(tmp_path):
    image_path = tmp_path / "small.png"

    image = Image.new("RGB", (300, 400), "white")
    image.save(image_path)

    result = check_image_quality(image_path)

    assert result["valid"] is False
  
