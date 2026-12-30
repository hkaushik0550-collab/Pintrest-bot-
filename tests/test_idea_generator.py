
import json
from types import SimpleNamespace

from modules import idea_generator


VALID_IDEAS = {
    "ideas": [
        {
            "idea_title": "Creative Small-Space Storage",
            "concept": "Practical storage inspiration for compact homes.",
            "visual_direction": "A bright, organised small room.",
            "category": "home decor",
        }
    ]
}


def mock_gemini(monkeypatch, response_text):
    monkeypatch.setattr(
        idea_generator.settings,
        "validate_generation",
        lambda: None,
    )
    monkeypatch.setattr(
        idea_generator.settings,
        "categories",
        ("home decor",),
    )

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

    research = [
        {
            "category": "home decor",
            "title": "Small home inspiration",
        }
    ]

    result = idea_generator.generate_ideas(research)

    assert len(result) == 1
    assert result[0]["idea_title"] == (
        "Creative Small-Space Storage"
    )
    assert result[0]["concept"]


def test_returns_empty_list_without_research(monkeypatch):
    mock_gemini(monkeypatch, json.dumps(VALID_IDEAS))

    result = idea_generator.generate_ideas([])

    assert result == []


def test_handles_invalid_json(monkeypatch):
    mock_gemini(monkeypatch, "Not valid JSON")

    research = [{"category": "home decor", "title": "Storage ideas"}]

    result = idea_generator.generate_ideas(research)

    assert result == []


def test_handles_empty_response(monkeypatch):
    mock_gemini(monkeypatch, None)

    research = [{"category": "home decor", "title": "Storage ideas"}]

    result = idea_generator.generate_ideas(research)

    assert result == []


def test_ignores_incomplete_ideas(monkeypatch):
    incomplete = {
        "ideas": [
            {
                "idea_title": "Incomplete idea"
            }
        ]
    }
    mock_gemini(monkeypatch, json.dumps(incomplete))

    research = [{"category": "home decor", "title": "Storage ideas"}]

    result = idea_generator.generate_ideas(research)

    assert result == []
    
