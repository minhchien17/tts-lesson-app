"""Automatic checks. Run with:  uv run pytest   (or: python -m pytest)"""

import base64
import io
import sys
import wave
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app  # noqa: E402
from providers import DemoProvider, GeminiProvider, KokoroProvider  # noqa: E402
from providers.base import ProviderError  # noqa: E402


def make_config(tmp_path):
    class TestConfig:
        DATA_DIR = tmp_path
        DATABASE_PATH = tmp_path / "speeches.db"
        AUDIO_DIR = tmp_path / "audio"
        MODELS_DIR = tmp_path / "models"
        SETTINGS_PATH = tmp_path / "settings.json"
        GEMINI_API_KEY = ""
        MAX_TEXT_LENGTH = 500
        DEMO_MODE = True
    return TestConfig


@pytest.fixture
def client(tmp_path):
    config = make_config(tmp_path)
    providers = {
        "kokoro": KokoroProvider(config.MODELS_DIR),  # not downloaded: not ready
        "gemini": GeminiProvider(""),
        "demo": DemoProvider(),
    }
    app = create_app(config, providers=providers, start_downloads=False)
    app.testing = True
    return app.test_client()


def speak(client, **kwargs):
    body = {"text": "Hello class!", "voice": "demo:cleo", "accent": "en-GB", "tone": "cheerful"}
    body.update(kwargs)
    return client.post("/api/speak", json=body)


def test_pages_load(client):
    for page in ("/", "/library", "/settings"):
        assert client.get(page).status_code == 200
    assert client.get("/history").status_code == 302


def test_voices_list(client):
    voices = client.get("/api/voices").get_json()
    kokoro = [v for v in voices if v["provider"] == "kokoro"]
    gemini = [v for v in voices if v["provider"] == "gemini"]
    assert {a for v in kokoro for a in v["accents"]} == {"en-US", "en-GB"}
    assert all(v["accents"] == ["en-US", "en-GB", "en-AU"] for v in gemini)
    assert not any(v["ready"] for v in gemini)  # no key yet
    assert {v["gender"] for v in kokoro} == {"Female", "Male"}


def test_speak_saves_mp3_and_downloads(client):
    response = speak(client, tags="Unit 5, listening")
    assert response.status_code == 200
    data = response.get_json()
    audio = client.get(data["audio_url"]).data
    assert audio[:3] == b"ID3" or audio[0] == 0xFF  # an MP3 file
    download = client.get(data["download_url"])
    assert "attachment" in download.headers["Content-Disposition"]
    assert ".mp3" in download.headers["Content-Disposition"]


def test_custom_tone(client):
    assert speak(client, tone="like a pirate").status_code == 200
    assert "like a pirate" in client.get("/library").get_data(as_text=True)


def test_neutral_only_voice_refuses_feelings(client):
    response = speak(client, voice="demo:anna", accent="en-US", tone="sad")
    assert "neutral" in response.get_json()["error"]


def test_locked_voices_explain_what_to_do(client):
    response = speak(client, voice="gemini:Kore", accent="en-AU")
    assert "Google key" in response.get_json()["error"]
    response = speak(client, voice="kokoro:bf_emma", tone="neutral")
    assert "isn't ready" in response.get_json()["error"]


def test_search_by_words_tone_voice_accent_tag(client):
    speak(client, text="The weather is sunny", tags="Unit 5")
    speak(client, text="I feel sad today", tone="sad", accent="en-AU", tags="Unit 6")
    speak(client, text="Plain words", voice="demo:anna", accent="en-US", tone="neutral")

    def found(query):
        return client.get("/library?" + query).get_data(as_text=True)

    assert "sunny" in found("words=weather") and "sad today" not in found("words=weather")
    assert "sad today" in found("tone=sad") and "sunny" not in found("tone=sad")
    assert "Plain words" in found("voice=demo:anna") and "sunny" not in found("voice=demo:anna")
    assert "sunny" in found("tag=unit+5") and "sad today" not in found("tag=Unit+5")
    assert "sad today" in found("accent=en-AU") and "sunny" not in found("accent=en-AU")


def test_edit_tags_and_delete(client):
    speech_id = speak(client).get_json()["id"]
    client.post(f"/speech/{speech_id}/tags", data={"tags": "Unit 9"})
    assert "Hello class" in client.get("/library?tag=Unit+9").get_data(as_text=True)
    client.post(f"/speech/{speech_id}/delete")
    assert "Hello class" not in client.get("/library").get_data(as_text=True)


def test_errors_are_friendly(client):
    assert "type some text" in speak(client, text="  ").get_json()["error"]
    assert "too long" in speak(client, text="a" * 501).get_json()["error"]
    assert "choose a voice" in speak(client, voice="nope").get_json()["error"]


def test_saving_a_bad_google_key_is_refused(client):
    response = client.post("/api/settings/gemini", json={"key": "short"})
    assert response.status_code == 400


# ---------- Google Gemini, with Google's answers faked ----------

class FakeResponse:
    def __init__(self, status, payload):
        self.status_code, self._payload = status, payload
        self.ok = status < 400
        self.text = str(payload)

    def json(self):
        return self._payload


def wav_bytes():
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(24000)
        w.writeframes(b"\x00\x00" * 2400)
    return buffer.getvalue()


def audio_answer(data, mime="audio/wav"):
    return FakeResponse(200, {"candidates": [{"content": {"parts": [
        {"inlineData": {"mimeType": mime, "data": base64.b64encode(data).decode()}}]}}]})


def test_gemini_request_and_wav_answer(monkeypatch):
    sent = []

    def fake_post(url, headers, json, timeout):
        sent.append((url, headers, json))
        return audio_answer(wav_bytes())

    monkeypatch.setattr("providers.gemini_provider.requests.post", fake_post)
    provider = GeminiProvider("test-key-123456789012345")
    voice = provider.list_voices()[0]
    mp3 = provider.synthesize("Hi there", voice, "en-AU", "sad", 0.7)
    assert mp3[:3] == b"ID3" or mp3[0] == 0xFF
    url, headers, body = sent[0]
    assert "gemini-3.8-flash-tts" in url
    assert headers["x-goog-api-key"] == "test-key-123456789012345"
    part = body["contents"][0]["parts"][0]
    assert part["text"] == "Hi there"
    style = part["speech_metadata"]["style"]
    assert "Australian" in style and "sad" in style and "slowly" in style
    assert body["generationConfig"]["responseModalities"] == ["AUDIO"]


def test_gemini_falls_back_to_older_format_and_raw_pcm(monkeypatch):
    answers = [FakeResponse(400, {"error": {"message": "Unknown name speech_metadata"}}),
               audio_answer(b"\x00\x00" * 2400, "audio/L16;codec=pcm;rate=24000")]
    sent = []

    def fake_post(url, headers, json, timeout):
        sent.append(json)
        return answers.pop(0)

    monkeypatch.setattr("providers.gemini_provider.requests.post", fake_post)
    provider = GeminiProvider("test-key-123456789012345")
    provider.synthesize("Hi", provider.list_voices()[0], "en-GB", "cheerful", 1.0)
    older = sent[1]["contents"][0]["parts"][0]["text"]
    assert older.startswith("Speak with a natural British") and older.endswith("Hi")
    voice_config = sent[1]["generationConfig"]["speechConfig"]["voiceConfig"]
    assert "prebuiltVoiceConfig" in voice_config


def test_gemini_daily_limit_message(monkeypatch):
    monkeypatch.setattr("providers.gemini_provider.requests.post",
                        lambda *a, **k: FakeResponse(429, {"error": {"message": "quota"}}))
    provider = GeminiProvider("test-key-123456789012345")
    with pytest.raises(ProviderError, match="today's free"):
        provider.synthesize("Hi", provider.list_voices()[0], "en-US", "neutral", 1.0)
