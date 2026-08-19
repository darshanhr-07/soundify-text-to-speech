from pathlib import Path
from unittest.mock import patch

from backend.app import create_app
from backend.speech_service import SpeechResult


def test_health_and_frontend_routes() -> None:
    client = create_app().test_client()

    assert client.get("/api/health").get_json() == {
        "status": "ok",
        "service": "text-to-speech",
    }
    assert client.get("/").status_code == 200


def test_synthesize_rejects_empty_text() -> None:
    client = create_app().test_client()

    response = client.post("/api/synthesize", json={"text": "", "language": "English"})

    assert response.status_code == 422
    assert response.get_json()["code"] == "EMPTY_TEXT"


def test_synthesize_returns_audio_and_translated_text(tmp_path: Path) -> None:
    audio_path = tmp_path / "speech.mp3"
    audio_path.write_bytes(b"fake-audio")
    result = SpeechResult(audio_path, "audio/mpeg", "speech-hindi.mp3", "नमस्ते")
    client = create_app().test_client()

    with patch("backend.app.synthesize", return_value=result):
        response = client.post(
            "/api/synthesize",
            json={"text": "hello", "language": "Hindi", "rate": 150, "volume": 1.0},
        )

    assert response.status_code == 200
    assert response.mimetype == "audio/mpeg"
    assert response.data == b"fake-audio"
    assert response.headers["X-Speech-Filename"] == "speech-hindi.mp3"
    assert response.headers["X-Translated-Text"]
