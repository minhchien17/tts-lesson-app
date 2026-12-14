"""Automatic checks. Run with:  uv run pytest   (or: python -m pytest)"""

import base64
import io
import sys
import wave
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app  # noqa: E402
from providers import (DemoProvider, EdgeProvider, FishProvider, GeminiProvider,  # noqa: E402
                       KokoroProvider)
from providers.base import TONES, ProviderError  # noqa: E402


def make_config(tmp_path):
    class TestConfig:
        FISH_API_KEY = ""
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
        "edge": EdgeProvider(),
        "gemini": GeminiProvider(""),
        "demo": DemoProvider(),
    }
    providers["fish"] = FishProvider("")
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
    assert all(len(v["accents"]) >= 10 and "en-VN" in v["accents"] for v in gemini)
    edge = [v for v in voices if v["provider"] == "edge"]
    for accent in ("en-GB", "en-US", "en-AU", "en-NZ", "en-CA", "en-IN", "en-SG", "en-PH"):
        assert any(accent in v["accents"] for v in edge), accent
    assert all(v["ready"] for v in edge)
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


def test_gemini_moves_to_next_model_when_one_is_used_up(monkeypatch):
    urls = []

    def fake_post(url, headers, json, timeout):
        urls.append(url)
        if "3.8-flash-tts:" in url:
            return FakeResponse(429, {"error": {"message": "quota"}})
        return audio_answer(wav_bytes())

    monkeypatch.setattr("providers.gemini_provider.requests.post", fake_post)
    provider = GeminiProvider("test-key-123456789012345")
    voice = provider.list_voices()[0]
    provider.synthesize("Hi", voice, "en-IN", "cheerful", 1.0)
    assert "3.8-flash-lite-tts" in urls[-1]
    urls.clear()
    provider.synthesize("Again", voice, "en-IN", "cheerful", 1.0)
    assert len(urls) == 1 and "3.8-flash-lite-tts" in urls[0]  # skips the used-up one


def test_gemini_all_used_up_message(monkeypatch):
    monkeypatch.setattr("providers.gemini_provider.requests.post",
                        lambda *a, **k: FakeResponse(429, {"error": {"message": "quota"}}))
    provider = GeminiProvider("test-key-123456789012345")
    with pytest.raises(ProviderError, match="all of today's free"):
        provider.synthesize("Hi", provider.list_voices()[0], "en-US", "neutral", 1.0)


def test_gemini_bad_key_message(monkeypatch):
    monkeypatch.setattr("providers.gemini_provider.requests.post",
                        lambda *a, **k: FakeResponse(400, {"error": {"message": "API key not valid."}}))
    provider = GeminiProvider("test-key-123456789012345")
    with pytest.raises(ProviderError, match="didn't accept your key"):
        provider.synthesize("Hi", provider.list_voices()[0], "en-US", "neutral", 1.0)


def test_edge_speed_and_errors(monkeypatch):
    assert EdgeProvider.rate_text(0.7) == "-30%" and EdgeProvider.rate_text(1.15) == "+15%"
    provider = EdgeProvider()

    async def broken(*args):
        raise OSError("no internet")

    monkeypatch.setattr(provider, "_speak", broken)
    with pytest.raises(ProviderError, match="internet"):
        provider.synthesize("Hi", provider.list_voices()[0], "en-GB")


# ---------- Fish Audio, with its answers faked ----------

class FakeBinary(FakeResponse):
    def __init__(self, status, content, content_type="audio/mpeg"):
        super().__init__(status, {})
        self.content = content
        self.headers = {"Content-Type": content_type}


def test_fish_feeling_cues():
    assert FishProvider.add_cue("Hello", "cheerful") == "[happy] Hello"
    assert FishProvider.add_cue("Hello", "neutral") == "Hello"
    assert FishProvider.add_cue("Hello", "like a [pirate]") == "[like a pirate] Hello"


def test_fish_request(monkeypatch):
    sent = {}

    def fake_post(url, json, timeout, headers):
        sent.update(url=url, json=json, headers=headers)
        return FakeBinary(200, b"ID3fake-mp3")

    monkeypatch.setattr("providers.fish_provider.requests.post", fake_post)
    provider = FishProvider("fish-key-1234567890", [{"id": "abc123", "name": "Linh",
                                                     "gender": "Female", "accent": "en-VN"}])
    voice = provider.list_voices()[0]
    assert voice.accents == ["en-VN"] and "sad" in voice.tones
    assert provider.synthesize("Hi", voice, "en-VN", "sad", 0.85) == b"ID3fake-mp3"
    assert sent["url"] == "https://api.fish.audio/v1/tts"
    assert sent["headers"]["model"] == "s3-pro-free"
    assert sent["headers"]["Authorization"] == "Bearer fish-key-1234567890"
    assert sent["json"]["text"] == "[sad] Hi"
    assert sent["json"]["reference_id"] == "abc123"
    assert sent["json"]["prosody"] == {"speed": 0.85}


def test_fish_search_results(monkeypatch):
    answer = FakeResponse(200, {"total": 2, "items": [
        {"_id": "v1", "type": "tts", "title": "Vietnamese English teacher", "tags": ["female", "english"],
         "description": "A woman", "samples": [{"audio": "https://example.com/a.mp3"}], "task_count": 50},
        {"_id": "v2", "type": "tts", "title": "Old man narrator", "tags": ["male"], "samples": [],
         "task_count": 9},
    ]})
    monkeypatch.setattr("providers.fish_provider.requests.get", lambda *a, **k: answer)
    found = FishProvider("fish-key-1234567890").search_voices("Vietnamese")
    assert [v["id"] for v in found] == ["v1", "v2"]
    assert found[0]["gender_guess"] == "Female" and found[0]["sample"].endswith("a.mp3")
    assert found[1]["gender_guess"] == "Male"


def test_fish_add_and_remove_voice(client, tmp_path):
    response = client.post("/api/fish/voices", json={"id": "v1", "name": "Linh", "gender": "Female",
                                                     "accent": "en-VN"})
    assert response.get_json()["ok"]
    voices = client.get("/api/voices").get_json()
    linh = [v for v in voices if v["provider"] == "fish"]
    assert linh and linh[0]["name"] == "Linh" and linh[0]["accents"] == ["en-VN"]
    assert not linh[0]["ready"]  # no Fish key yet
    assert "Fish Audio key" in speak(client, voice="fish:v1", accent="en-VN").get_json()["error"]
    client.delete("/api/fish/voices/v1")
    assert not [v for v in client.get("/api/voices").get_json() if v["provider"] == "fish"]


# ---------- Cat voices ----------

def test_cat_voice_effects(client):
    for effect in ("cat", "kitten", "meow"):
        response = speak(client, voice="demo:anna", accent="en-US", tone="sad", effect=effect)
        assert response.status_code == 200, response.get_json()  # feelings work in cat mode
        audio = client.get(response.get_json()["audio_url"]).data
        assert audio[:3] == b"ID3" or audio[0] == 0xFF
    page = client.get("/library").get_data(as_text=True)
    assert "Kitten voice" in page and "Pure meow" in page
    download = client.get(f"/download/{response.get_json()['id']}")
    assert "_meow.mp3" in download.headers["Content-Disposition"]


def test_cat_sounds_for_every_feeling():
    from services import cat_voice
    for tone in list(TONES) + ["like a pirate"]:
        sound = cat_voice.cat_language("Hello there, class! Ready?", tone)
        assert len(sound) > cat_voice.RATE * 0.5 and abs(sound).max() <= 1.0
        assert len(cat_voice.mood_sound(tone)) > 1000


def test_pitch_shift_keeps_length_and_raises_pitch():
    import numpy as np
    from services import cat_voice
    rate = cat_voice.RATE
    t = np.arange(rate) / rate
    tone = np.sin(2 * np.pi * 200 * t).astype(np.float32)
    shifted = cat_voice.pitch_shift(tone, 1.5)
    assert abs(len(shifted) - len(tone)) < rate * 0.05
    spectrum = np.abs(np.fft.rfft(shifted[2000:-2000]))
    peak = np.fft.rfftfreq(len(shifted) - 4000, 1 / rate)[np.argmax(spectrum)]
    assert 280 < peak < 320  # 200 Hz x 1.5


def test_old_library_gets_new_column(tmp_path):
    import sqlite3
    from database.db import init_db
    path = tmp_path / "old.db"
    with sqlite3.connect(path) as c:
        c.execute("CREATE TABLE speeches (id INTEGER PRIMARY KEY, text TEXT, provider TEXT, voice_id TEXT,"
                  " voice_name TEXT, gender TEXT, accent TEXT, tone TEXT, speed REAL, audio_file TEXT,"
                  " created_at TEXT)")
    init_db(path)
    with sqlite3.connect(path) as c:
        assert "effect" in [row[1] for row in c.execute("PRAGMA table_info(speeches)")]
