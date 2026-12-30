
import json
from types import SimpleNamespace

import pytest

from modules import idea_generator


VALID_IDEAS = [
    {
        "category": "home decor",
        "idea": "Creative space-saving storage",
        "reason": "Useful for small homes",
        "image_prompt": "Photorealistic storage inspiration",
    },
    {
        "category": "gadgets",
        "idea": "Interesting everyday desk gadget",
        "reason": "Practical and visually appealing",
        "image_prompt": "Photorealistic desk gadget",
    },
]


def mock_gemini(monkeypatch, response_text):
    fake_response = SimpleNamespace(text=response_text)

    fake_models = SimpleNamespace(
        generate_content=lambda **kwargs: fake_response
    )

    fake_client = SimpleNamespace(models=fake_models)

    monkeypatch.setattr(
        idea_generator.genai,
        "Client",
        lambda **kwargs: fake_client,
    )


def test_generates_ideas(monkeypatch):
    mock_gemini(monkeypatch, json.dumps(VALID_IDEAS))

    result = idea_generator.generate_ideas([])

    assert isinstance(result, list)
    assert len(result) == 2
    assert result[0]["idea"] == VALID_IDEAS[0]["idea"]


def test_rejects_invalid_json(monkeypatch):
    mock_gemini(monkeypatch, "Not valid JSON")

    with pytest.raises((ValueError, json.JSONDecodeError)):
        idea_generator.generate_ideas([])


def test_rejects_empty_response(monkeypatch):
    mock_gemini(monkeypatch, None)

    with pytest.raises((ValueError, RuntimeError)):
        idea_generator.generate_ideas([])


def test_rejects_non_list_response(monkeypatch):
    mock_gemini(monkeypatch, json.dumps({"idea": "One idea"}))

    with pytest.raises((ValueError, TypeError)):
        idea_generator.generate_ideas([])


def test_rejects_incomplete_idea(monkeypatch):
    incomplete = [{"category": "decor", "idea": "Storage idea"}]
    mock_gemini(monkeypatch, json.dumps(incomplete))

    with pytest.raises((ValueError, KeyError)):
        idea_generator.generate_ideas([])
      
