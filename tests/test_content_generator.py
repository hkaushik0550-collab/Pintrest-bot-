
import json
from types import SimpleNamespace

import pytest

from modules import content_generator


VALID_CONTENT = {
    "title": "Clever Kitchen Finds",
    "description": "Useful ideas for a more organised kitchen.",
    "keywords": ["kitchen", "gadgets", "organisation"],
    "alt_text": "A set of useful kitchen items on a counter.",
    "image_prompt": "Photorealistic kitchen product photography.",
}


def mock_gemini(monkeypatch, response_text):
    """Replace Gemini with a predictable test response."""

    monkeypatch.setattr(
        content_generator.settings,
        "validate_generation",
        lambda: None,
    )

    fake_response = SimpleNamespace(text=response_text)

    fake_models = SimpleNamespace(
        generate_content=lambda **kwargs: fake_response
    )

    fake_client = SimpleNamespace(models=fake_models)

    monkeypatch.setattr(
        content_generator.genai,
        "Client",
        lambda **kwargs: fake_client,
    )


def test_generates_valid_content(monkeypatch):
    mock_gemini(monkeypatch, json.dumps(VALID_CONTENT))

    result = content_generator.generate_pin_content("home decor")

    assert result["title"] == VALID_CONTENT["title"]
    assert isinstance(result["keywords"], list)
    assert result["image_prompt"]


def test_accepts_json_inside_code_fence(monkeypatch):
    response = "```json\n" + json.dumps(VALID_CONTENT) + "\n```"
    mock_gemini(monkeypatch, response)

    result = content_generator.generate_pin_content("kitchen finds")

    assert result == VALID_CONTENT


def test_rejects_invalid_json(monkeypatch):
    mock_gemini(monkeypatch, "This is not JSON")

    with pytest.raises(ValueError, match="invalid JSON"):
        content_generator.generate_pin_content("gadgets")


def test_rejects_missing_required_field(monkeypatch):
    incomplete = VALID_CONTENT.copy()
    del incomplete["alt_text"]

    mock_gemini(monkeypatch, json.dumps(incomplete))

    with pytest.raises(ValueError, match="alt_text"):
        content_generator.generate_pin_content("lifestyle")


def test_rejects_keywords_that_are_not_a_list(monkeypatch):
    invalid = VALID_CONTENT.copy()
    invalid["keywords"] = "kitchen, gadgets"

    mock_gemini(monkeypatch, json.dumps(invalid))

    with pytest.raises(ValueError, match="Keywords must be a list"):
        content_generator.generate_pin_content("kitchen")


def test_rejects_non_text_keywords(monkeypatch):
    invalid = VALID_CONTENT.copy()
    invalid["keywords"] = ["kitchen", 123]

    mock_gemini(monkeypatch, json.dumps(invalid))

    with pytest.raises(ValueError, match="Every keyword must be text"):
        content_generator.generate_pin_content("kitchen")


def test_rejects_empty_response(monkeypatch):
    mock_gemini(monkeypatch, None)

    with pytest.raises(RuntimeError, match="empty response"):
        content_generator.generate_pin_content("home decor")


def test_requires_api_key(monkeypatch):
    def reject_missing_key():
        raise RuntimeError("GEMINI_API_KEY is missing.")

    monkeypatch.setattr(
        content_generator.settings,
        "validate_generation",
        reject_missing_key,
    )

    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        content_generator.generate_pin_content("gadgets")
        
