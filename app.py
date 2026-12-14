"""
Lesson Voices: the easiest way to start it is to double-click the
"Start Lesson Voices" file for your computer (see README).

Advanced: run `python app.py`, then open http://localhost:8765
"""

import sys
import threading
import webbrowser

from flask import (Flask, abort, jsonify, redirect, render_template, request,
                   send_from_directory, url_for)

from config import Config
from database.db import init_db
from providers import ACCENTS, TONES, GeminiProvider, ProviderError, build_providers
from services.search_service import SearchService
from services.settings_store import SettingsStore
from services.speech_service import SpeechService, accent_label, tone_label


def create_app(config=Config, providers=None, start_downloads=True):
    app = Flask(__name__)
    init_db(config.DATABASE_PATH)
    config.AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    settings = SettingsStore(config.SETTINGS_PATH)
    providers = providers if providers is not None else build_providers(config, settings)
    speech = SpeechService(providers, config)
    search = SearchService(config)

    kokoro = providers.get("kokoro")
    if kokoro and start_downloads:
        kokoro.start_download()

    @app.context_processor
    def helpers():
        return {"accents": ACCENTS, "tones": TONES, "tone_label": tone_label,
                "accent_label": accent_label}

    # ---------- Pages ----------

    @app.route("/")
    def index():
        return render_template(
            "index.html", max_length=config.MAX_TEXT_LENGTH,
            tags=search.filter_options()["tags"],
            gemini_ready=providers.get("gemini") and providers["gemini"].is_ready(),
        )

    @app.route("/library")
    def library():
        filters = {name: request.args.get(name, "").strip()
                   for name in ("words", "tone", "voice", "accent", "tag")}
        return render_template(
            "library.html", speeches=search.search(**filters), filters=filters,
            options=search.filter_options(), any_filter=any(filters.values()),
        )

    @app.route("/history")  # old address
    def history():
        return redirect(url_for("library", **request.args))

    @app.route("/settings")
    def settings_page():
        gemini = providers.get("gemini")
        key = gemini.api_key if gemini else ""
        masked = f"{key[:4]}••••••••{key[-4:]}" if len(key) > 8 else ""
        return render_template("settings.html", gemini_ready=bool(key), masked_key=masked)

    # ---------- Actions used by the page's JavaScript ----------

    @app.route("/api/status")
    def api_status():
        return jsonify({
            "kokoro": kokoro.status if kokoro else {"state": "ready", "progress": 100},
            "gemini": bool(providers.get("gemini") and providers["gemini"].is_ready()),
        })

    @app.route("/api/retry-download", methods=["POST"])
    def api_retry_download():
        if kokoro:
            kokoro.start_download()
        return jsonify({"ok": True})

    @app.route("/api/voices")
    def api_voices():
        return jsonify(speech.all_voices())

    @app.route("/api/speak", methods=["POST"])
    def api_speak():
        data = request.get_json(silent=True) or {}
        try:
            speech_id = speech.create_speech(
                text=data.get("text", ""),
                voice_key=data.get("voice", ""),
                accent=data.get("accent", ""),
                tone=data.get("tone", "neutral"),
                speed=data.get("speed", 1.0),
                tags=data.get("tags", ""),
            )
        except ProviderError as exc:
            return jsonify({"error": str(exc)}), 400
        saved = search.get(speech_id)
        return jsonify({
            "id": speech_id,
            "audio_url": url_for("audio", file_name=saved["audio_file"]),
            "download_url": url_for("download", speech_id=speech_id),
        })

    @app.route("/api/settings/gemini", methods=["POST", "DELETE"])
    def api_gemini_key():
        if request.method == "DELETE":
            settings.set("gemini_api_key", "")
            providers["gemini"] = GeminiProvider(config.GEMINI_API_KEY)
            speech.providers = providers
            return jsonify({"ok": True, "message": "Google key removed."})
        key = ((request.get_json(silent=True) or {}).get("key") or "").strip()
        if len(key) < 20:
            return jsonify({"ok": False, "message": "That doesn't look like a Google key. "
                            "It is a long code that usually starts with “AIza” or “AQ.”."}), 400
        ok, message = GeminiProvider.check_key(key)
        if ok:
            settings.set("gemini_api_key", key)
            providers["gemini"] = GeminiProvider(key)
            speech.providers = providers
        return jsonify({"ok": ok, "message": message}), (200 if ok else 400)

    # ---------- Audio files ----------

    @app.route("/audio/<path:file_name>")
    def audio(file_name):
        return send_from_directory(config.AUDIO_DIR, file_name)

    @app.route("/download/<int:speech_id>")
    def download(speech_id):
        saved = search.get(speech_id)
        if not saved:
            abort(404)
        first_words = "_".join(saved["text"].split()[:5])
        safe = "".join(c for c in first_words if c.isalnum() or c in "_-")[:40] or "speech"
        tone = "".join(c for c in saved["tone"] if c.isalnum())[:15] or "tone"
        nice_name = f"{speech_id:04d}_{safe}_{saved['voice_name']}_{tone}.mp3"
        return send_from_directory(
            config.AUDIO_DIR, saved["audio_file"], as_attachment=True, download_name=nice_name
        )

    # ---------- Editing saved speeches ----------

    @app.route("/speech/<int:speech_id>/tags", methods=["POST"])
    def update_tags(speech_id):
        if not search.get(speech_id):
            abort(404)
        search.update_tags(speech_id, request.form.get("tags", ""))
        return redirect(request.referrer or url_for("library"))

    @app.route("/speech/<int:speech_id>/delete", methods=["POST"])
    def delete_speech(speech_id):
        if not search.delete(speech_id):
            abort(404)
        return redirect(request.referrer or url_for("library"))

    return app


def main():
    app = create_app()
    address = f"http://localhost:{Config.PORT}"
    print("\n  🐱  Lesson Voices is running!")
    print(f"  Open {address} in your web browser.")
    print("  Keep this window open while you use the app. Close it to stop.\n")
    if "--no-browser" not in sys.argv:
        threading.Timer(1.5, lambda: webbrowser.open(address)).start()
    from waitress import serve
    serve(app, host="127.0.0.1", port=Config.PORT, threads=4)


if __name__ == "__main__":
    main()
