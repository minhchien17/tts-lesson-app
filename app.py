"""
Start the app with:   python app.py
Then open:            http://localhost:5000
"""

from flask import (Flask, abort, jsonify, redirect, render_template, request,
                   send_from_directory, url_for)

from config import Config
from database.db import init_db
from providers import ACCENTS, ProviderError, build_provider
from services.search_service import SearchService
from services.speech_service import SpeechService


def create_app(config=Config, provider=None):
    app = Flask(__name__)
    init_db(config.DATABASE_PATH)
    config.AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    search = SearchService(config)
    state = {"provider": provider, "speech": None}

    def get_speech_service():
        """Build the voice service the first time it's needed."""
        if state["speech"] is None:
            if state["provider"] is None:
                state["provider"] = build_provider(config)
            state["speech"] = SpeechService(state["provider"], config)
        return state["speech"]

    # ---------- Pages ----------

    @app.route("/")
    def index():
        error, label = None, ""
        try:
            label = get_speech_service().provider.label
        except ProviderError as exc:
            error = str(exc)
        return render_template(
            "index.html", accents=ACCENTS, provider_label=label, setup_error=error,
            max_length=config.MAX_TEXT_LENGTH, tags=search.filter_options()["tags"],
        )

    @app.route("/history")
    def history():
        filters = {
            "words": request.args.get("words", "").strip(),
            "tone": request.args.get("tone", ""),
            "voice": request.args.get("voice", ""),
            "accent": request.args.get("accent", ""),
            "tag": request.args.get("tag", ""),
        }
        return render_template(
            "history.html", speeches=search.search(**filters), filters=filters,
            options=search.filter_options(), accents=ACCENTS,
        )

    # ---------- Actions used by the page's JavaScript ----------

    @app.route("/api/voices")
    def api_voices():
        try:
            voices = get_speech_service().provider.list_voices()
        except ProviderError as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify([v.to_dict() for v in voices])

    @app.route("/api/speak", methods=["POST"])
    def api_speak():
        data = request.get_json(silent=True) or {}
        try:
            speech_id = get_speech_service().create_speech(
                text=data.get("text", ""),
                voice_id=data.get("voice_id", ""),
                tone=data.get("tone", "neutral"),
                speed=data.get("speed", 1.0),
                tags=data.get("tags", ""),
            )
        except ProviderError as exc:
            return jsonify({"error": str(exc)}), 400
        speech = search.get(speech_id)
        return jsonify({
            "id": speech_id,
            "audio_url": url_for("audio", file_name=speech["audio_file"]),
            "download_url": url_for("download", speech_id=speech_id),
        })

    # ---------- Audio files ----------

    @app.route("/audio/<path:file_name>")
    def audio(file_name):
        return send_from_directory(config.AUDIO_DIR, file_name)

    @app.route("/download/<int:speech_id>")
    def download(speech_id):
        speech = search.get(speech_id)
        if not speech:
            abort(404)
        extension = speech["audio_file"].rsplit(".", 1)[-1]
        first_words = "_".join(speech["text"].split()[:5])
        safe = "".join(c for c in first_words if c.isalnum() or c in "_-")[:40] or "speech"
        nice_name = f"{speech_id:04d}_{safe}_{speech['voice_name']}_{speech['tone']}.{extension}"
        return send_from_directory(
            config.AUDIO_DIR, speech["audio_file"], as_attachment=True, download_name=nice_name
        )

    # ---------- Editing saved speeches ----------

    @app.route("/speech/<int:speech_id>/tags", methods=["POST"])
    def update_tags(speech_id):
        if not search.get(speech_id):
            abort(404)
        search.update_tags(speech_id, request.form.get("tags", ""))
        return redirect(request.referrer or url_for("history"))

    @app.route("/speech/<int:speech_id>/delete", methods=["POST"])
    def delete_speech(speech_id):
        if not search.delete(speech_id):
            abort(404)
        return redirect(request.referrer or url_for("history"))

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5000, debug=False)
