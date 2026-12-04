"""Functional tests for the language API: route -> LanguageService."""


def test_get_supported_languages(client):
    """Test the /api/speech/languages endpoint returns all supported languages."""
    response = client.get("/api/speech/languages")

    assert response.status_code == 200
    data = response.json()
    assert "languages" in data
    assert data["languages"] == [
        "Japanese",
        "English",
        "Chinese",
        "Korean",
        "German",
        "French",
        "Spanish",
        "Italian",
    ]
