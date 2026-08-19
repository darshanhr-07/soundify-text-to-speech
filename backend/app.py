"""Flask application for the browser-based text-to-speech tool."""

from __future__ import annotations

import os
from urllib.parse import quote
from pathlib import Path

from flask import Flask, jsonify, render_template, request, send_file

try:
    from backend.speech_service import (
        MAX_TEXT_LENGTH,
        SpeechServiceError,
        remove_audio,
        synthesize,
        translate,
    )
except ModuleNotFoundError:  # Direct execution: python backend/app.py
    from speech_service import (  # type: ignore[no-redef]
        MAX_TEXT_LENGTH,
        SpeechServiceError,
        remove_audio,
        synthesize,
        translate,
    )


def create_app() -> Flask:
    app = Flask(__name__, template_folder="../frontend", static_folder="../frontend", static_url_path="/static")
    app.config["MAX_TEXT_LENGTH"] = int(os.getenv("TTS_MAX_TEXT_LENGTH", MAX_TEXT_LENGTH))

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "service": "text-to-speech"})

    @app.post("/api/synthesize")
    def api_synthesize():
        payload = request.get_json(silent=True) or {}
        try:
            result = synthesize(
                payload.get("text"),
                payload.get("language"),
                payload.get("rate", 150),
                payload.get("volume", 1.0),
            )
        except SpeechServiceError as error:
            return jsonify({"error": error.message, "code": error.code}), error.status_code

        response = send_file(
            result.path,
            mimetype=result.media_type,
            as_attachment=False,
            download_name=result.filename,
            max_age=0,
        )
        response.headers["X-Speech-Filename"] = result.filename
        response.headers["X-Speech-Language"] = payload.get("language", "")
        if result.translated_text:
            response.headers["X-Translated-Text"] = quote(result.translated_text, safe="")
        response.call_on_close(lambda: remove_audio(Path(result.path)))
        return response

    @app.post("/api/translate")
    def api_translate():
        payload = request.get_json(silent=True) or {}
        try:
            translated_text = translate(payload.get("text"), payload.get("language"))
        except SpeechServiceError as error:
            return jsonify({"error": error.message, "code": error.code}), error.status_code
        return jsonify(
            {
                "source_text": payload.get("text", "").strip(),
                "translated_text": translated_text,
                "language": payload.get("language"),
            }
        )

    @app.errorhandler(413)
    def request_too_large(_error):
        return jsonify({"error": "The request is too large.", "code": "REQUEST_TOO_LARGE"}), 413

    return app


app = create_app()

if __name__ == "__main__":
    app.run(
        host=os.getenv("TTS_HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", os.getenv("TTS_PORT", "5000"))),
        debug=os.getenv("TTS_DEBUG", "0") == "1",
    )
