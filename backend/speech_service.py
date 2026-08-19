"""Speech generation services shared by the Flask API."""

from __future__ import annotations

import os
import tempfile
import threading
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pyttsx3

LANGUAGE_CODES = {
    "English": "en",
    "Hindi": "hi",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Tamil": "ta",
    "Telugu": "te",
}
SUPPORTED_LANGUAGES = frozenset(LANGUAGE_CODES)
MIN_RATE = 80
MAX_RATE = 300
MAX_TEXT_LENGTH = 2_000

_engine_lock = threading.Lock()


class SpeechServiceError(Exception):
    """An expected error while translating or synthesizing speech."""

    def __init__(self, message: str, code: str, status_code: int = 422) -> None:
        super().__init__(message)
        self.message = message
        self.code = code
        self.status_code = status_code


@dataclass(frozen=True)
class SpeechResult:
    """Generated audio and optional translated text."""

    path: Path
    media_type: str
    filename: str
    translated_text: str | None = None


def validate_request(
    text: Any,
    language: Any,
    rate: Any,
    volume: Any,
) -> tuple[str, str, int, float]:
    if not isinstance(text, str) or not text.strip():
        raise SpeechServiceError("Enter some text before generating speech.", "EMPTY_TEXT")
    if len(text.strip()) > MAX_TEXT_LENGTH:
        raise SpeechServiceError(
            f"Text must be {MAX_TEXT_LENGTH:,} characters or fewer.",
            "TEXT_TOO_LONG",
        )
    if not isinstance(language, str) or language not in SUPPORTED_LANGUAGES:
        raise SpeechServiceError(
            "Choose English, Hindi, Kannada, Malayalam, Tamil, or Telugu.",
            "UNSUPPORTED_LANGUAGE",
        )

    try:
        normalized_rate = int(rate)
    except (TypeError, ValueError) as error:
        raise SpeechServiceError("Speech rate must be a number.", "INVALID_RATE") from error
    if not MIN_RATE <= normalized_rate <= MAX_RATE:
        raise SpeechServiceError(
            f"Speech rate must be between {MIN_RATE} and {MAX_RATE}.",
            "INVALID_RATE",
        )

    try:
        normalized_volume = float(volume)
    except (TypeError, ValueError) as error:
        raise SpeechServiceError("Volume must be a number.", "INVALID_VOLUME") from error
    if not 0.0 <= normalized_volume <= 1.0:
        raise SpeechServiceError("Volume must be between 0 and 1.", "INVALID_VOLUME")

    return text.strip(), language, normalized_rate, normalized_volume


def _english_speech(text: str, _rate: int, volume: float) -> SpeechResult:
    output = Path(tempfile.mkstemp(prefix="tts_", suffix=".wav")[1])
    try:
        with _engine_lock:
            engine = pyttsx3.init()
            try:
                # The web player applies the selected rate to every language.
                engine.setProperty("rate", 150)
                engine.setProperty("volume", volume)
                engine.save_to_file(text, str(output))
                engine.runAndWait()
            finally:
                engine.stop()
        if not output.exists() or output.stat().st_size == 0:
            return _english_online_fallback(text, _rate)
    except Exception:
        output.unlink(missing_ok=True)
        return _english_online_fallback(text, _rate)
    return SpeechResult(output, "audio/wav", "speech-english.wav")


def _english_online_fallback(text: str, rate: int) -> SpeechResult:
    """Use an online English file only when local Windows export is unavailable."""
    try:
        from gtts import gTTS

        output = Path(tempfile.mkstemp(prefix="tts_", suffix=".mp3")[1])
        gTTS(text=text, lang="en", slow=rate < 120).save(str(output))
    except Exception as error:
        if "output" in locals():
            output.unlink(missing_ok=True)
        raise SpeechServiceError(
            "The local speech engine could not export audio, and online fallback failed.",
            "SYNTHESIS_FAILED",
            503,
        ) from error
    return SpeechResult(output, "audio/mpeg", "speech-english.mp3")


def _translated_speech(text: str, language: str) -> SpeechResult:
    try:
        from deep_translator import GoogleTranslator
        from gtts import gTTS
    except ImportError as error:
        raise SpeechServiceError(
            "Multilingual speech dependencies are not installed.",
            "MISSING_MULTILINGUAL_DEPENDENCIES",
            503,
        ) from error

    language_code = LANGUAGE_CODES[language]
    try:
        translated_text = GoogleTranslator(source="auto", target=language_code).translate(text)
        if not translated_text:
            raise RuntimeError("Translation returned no text")
        output = Path(tempfile.mkstemp(prefix="tts_", suffix=".mp3")[1])
        gTTS(text=translated_text, lang=language_code).save(str(output))
    except Exception as error:
        if "output" in locals():
            output.unlink(missing_ok=True)
        raise SpeechServiceError(
            f"Online {language} translation or speech generation failed. Check your connection.",
            "ONLINE_SPEECH_FAILED",
            503,
        ) from error
    return SpeechResult(output, "audio/mpeg", f"speech-{language_code}.mp3", translated_text)


def synthesize(text: Any, language: Any, rate: Any, volume: Any) -> SpeechResult:
    """Validate a request and generate a temporary audio file."""
    normalized_text, normalized_language, normalized_rate, normalized_volume = validate_request(
        text, language, rate, volume
    )
    if normalized_language == "English":
        return _english_speech(normalized_text, normalized_rate, normalized_volume)
    return _translated_speech(normalized_text, normalized_language)


def translate(text: Any, language: Any) -> str:
    """Translate text for the optional translation preview endpoint."""
    normalized_text, normalized_language, _, _ = validate_request(text, language, 150, 1.0)
    if normalized_language == "English":
        return normalized_text
    try:
        from deep_translator import GoogleTranslator

        return GoogleTranslator(
            source="auto", target=LANGUAGE_CODES[normalized_language]
        ).translate(normalized_text)
    except Exception as error:
        raise SpeechServiceError(
            f"Online {normalized_language} translation failed. Check your connection.",
            "TRANSLATION_FAILED",
            503,
        ) from error


def remove_audio(path: Path) -> None:
    """Remove an audio file after Flask finishes sending it."""
    try:
        path.unlink(missing_ok=True)
    except OSError:
        pass
