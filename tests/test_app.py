"""Automatic checks. Run with:  python -m pytest"""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app import create_app  # noqa: E402
from providers.azure_provider import AzureProvider  # noqa: E402
from providers.demo_provider import DemoProvider  # noqa: E402


@pytest.fixture
def client(tmp_path):
    class TestConfig:
        TTS_PROVIDER = "demo"
        DATA_DIR = tmp_path
        DATABASE_PATH = tmp_path / "speeches.db"
        AUDIO_DIR = tmp_path / "audio"
        MAX_TEXT_LENGTH = 500

    app = create_app(TestConfig, provider=DemoProvider())
    app.testing = True
    return app.test_client()


def speak(client, **kwargs):
    body = {"text": "Hello class!", "voice_id": "demo-gb-female", "tone": "cheerful"}
    body.update(kwargs)
    return client.post("/api/speak", json=body)


def test_pages_load(client):
    assert client.get("/").status_code == 200
    assert client.get("/history").status_code == 200


def test_voices_list(client):
    voices = client.get("/api/voices").get_json()
    accents = {v["accent"] for v in voices}
    assert accents == {"en-US", "en-GB", "en-AU"}


def test_speak_saves_and_downloads(client):
    response = speak(client, tags="Unit 5, listening")
    assert response.status_code == 200
    data = response.get_json()
    assert client.get(data["audio_url"]).data[:4] == b"RIFF"
    download = client.get(data["download_url"])
    assert "attachment" in download.headers["Content-Disposition"]


def test_search_by_words_tone_voice_tag(client):
    speak(client, text="The weather is sunny", tags="Unit 5")
    speak(client, text="I feel sad today", tone="sad", voice_id="demo-us-male", tags="Unit 6")

    def found(query):
        return client.get("/history?" + query).get_data(as_text=True)

    assert "sunny" in found("words=weather") and "sad today" not in found("words=weather")
    assert "sad today" in found("tone=sad") and "sunny" not in found("tone=sad")
    assert "sad today" in found("voice=demo-us-male")
    assert "sunny" in found("tag=unit+5") and "sad today" not in found("tag=Unit+5")
    assert "sunny" in found("accent=en-GB") and "sad today" not in found("accent=en-GB")


def test_edit_tags_and_delete(client):
    speech_id = speak(client).get_json()["id"]
    client.post(f"/speech/{speech_id}/tags", data={"tags": "Unit 9"})
    assert "Hello class" in client.get("/history?tag=Unit+9").get_data(as_text=True)
    client.post(f"/speech/{speech_id}/delete")
    assert "Hello class" not in client.get("/history").get_data(as_text=True)


def test_errors_are_friendly(client):
    assert "type some text" in speak(client, text="  ").get_json()["error"]
    assert "too long" in speak(client, text="a" * 501).get_json()["error"]
    assert "choose a voice" in speak(client, voice_id="nope").get_json()["error"]


def test_azure_ssml_is_safe_and_has_tone():
    provider = AzureProvider("key", "eastus")
    ssml = provider._build_ssml("Tom & Jerry <3", "en-GB-SoniaNeural", "cheerful", 0.8)
    assert "Tom &amp; Jerry &lt;3" in ssml
    assert 'style="cheerful"' in ssml
    assert 'rate="-20%"' in ssml
    assert 'xml:lang="en-GB"' in ssml
    neutral = provider._build_ssml("Hi", "en-US-JennyNeural", "neutral", 1.0)
    assert "express-as" not in neutral
