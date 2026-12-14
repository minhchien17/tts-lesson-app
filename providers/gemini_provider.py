"""
Google Gemini: expressive voices with tones (cheerful, sad, excited...).

- Needs a free Google API key. Paste it on the app's Settings page.
- Free every day up to Google's daily limit. Google has several voice
  models and each has its own free daily limit, so when one is used up
  the app moves on to the next one automatically.
- After all are used up it costs about 3 US cents per minute of audio,
  but only if you turn on billing in Google yourself.
- Any voice can try any accent (it's asked for in words).

Docs: https://ai.google.dev/gemini-api/docs/generate-content/speech-generation
"""

import base64
from datetime import date

import requests

from services.audio import pcm16_to_mp3, wav_to_mp3

from .base import ACCENTS, TONES, BaseProvider, ProviderError, Voice

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
MODELS_URL = "https://generativelanguage.googleapis.com/v1beta/models"
# Tried in this order. Each has its own free daily limit.
DEFAULT_MODELS = [
    "gemini-3.8-flash-tts",
    "gemini-3.8-flash-lite-tts",
    "gemini-3.1-flash-tts-preview",
    "gemini-2.5-flash-preview-tts",
]

# (id, gender, description, recommended)
VOICES = [
    ("Sulafat",  "Female", "Warm", True),
    ("Kore",     "Female", "Firm and clear", True),
    ("Aoede",    "Female", "Breezy", False),
    ("Leda",     "Female", "Youthful", False),
    ("Achernar", "Female", "Soft", False),
    ("Vindemiatrix", "Female", "Gentle", False),
    ("Laomedeia", "Female", "Upbeat", False),
    ("Gacrux",   "Female", "Mature", False),
    ("Achird",   "Male",   "Friendly", True),
    ("Puck",     "Male",   "Upbeat", True),
    ("Charon",   "Male",   "Informative", False),
    ("Iapetus",  "Male",   "Clear", False),
    ("Sadachbia", "Male",  "Lively", False),
    ("Algenib",  "Male",   "Gravelly", False),
    ("Sadaltager", "Male", "Knowledgeable", False),
    ("Umbriel",  "Male",   "Easy-going", False),
]

ACCENT_WORDS = {
    "en-US": "General American", "en-GB": "British (Southern English, RP)",
    "en-AU": "Australian", "en-NZ": "New Zealand", "en-CA": "Canadian",
    "en-IE": "Irish", "en-ZA": "South African",
    "en-IN": "Indian", "en-SG": "Singaporean", "en-PH": "Filipino",
    "en-HK": "Hong Kong", "en-VN": "Vietnamese", "en-CN": "Mainland Chinese",
    "en-JP": "Japanese", "en-KR": "Korean",
}


class GeminiProvider(BaseProvider):
    key = "gemini"
    label = "Google Gemini (tones)"
    needs_internet = True

    def __init__(self, api_key, models=None):
        self.api_key = (api_key or "").strip()
        self.models = models or DEFAULT_MODELS
        self._used_up = set()       # models whose free limit is used up today
        self._used_up_day = None

    def is_ready(self):
        return bool(self.api_key)

    def list_voices(self):
        return [
            Voice(id=vid, name=vid, gender=gender, accents=list(ACCENTS), provider=self.key,
                  tones=list(TONES), description=desc, recommended=rec, custom_tone=True)
            for vid, gender, desc, rec in VOICES
        ]

    # ---------- Building the request ----------

    @staticmethod
    def style_text(accent, tone, speed):
        if tone in TONES:
            mood = f"{TONES[tone]['describe']} tone"
        else:  # the teacher typed their own tone
            mood = f"this style: {tone.strip()}"
        pace = ""
        if speed <= 0.8:
            pace = " Speak slowly and clearly, like for English learners."
        elif speed >= 1.2:
            pace = " Speak quickly."
        return (f"Speak with a natural {ACCENT_WORDS.get(accent, 'American')} English accent, "
                f"in {mood}.{pace}")

    def _body(self, text, voice, style, modern):
        """
        modern=True:  the newest request shape (Gemini 3.8 TTS).
        modern=False: the older shape, still used by preview models.
        """
        if modern:
            part = {"text": text, "speech_metadata": {"style": style}}
            voice_config = {"voice": voice.id}
        else:
            part = {"text": f"{style} Read this aloud exactly:\n\n{text}"}
            voice_config = {"prebuiltVoiceConfig": {"voiceName": voice.id}}
        return {
            "contents": [{"role": "user", "parts": [part]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": voice_config},
            },
        }

    def _post(self, model, body):
        try:
            return requests.post(
                API_URL.format(model=model),
                headers={"x-goog-api-key": self.api_key, "Content-Type": "application/json"},
                json=body, timeout=120,
            )
        except requests.RequestException as error:
            raise ProviderError(
                "Could not reach Google. Check your internet connection, "
                "or use a free voice (they work offline)."
            ) from error

    @staticmethod
    def _message(response):
        try:
            return response.json().get("error", {}).get("message", "")
        except (ValueError, AttributeError):
            return response.text[:200]

    @staticmethod
    def _is_key_problem(response):
        message = GeminiProvider._message(response)
        return response.status_code == 401 or "API key" in message or "API_KEY" in message

    @staticmethod
    def _explain(response):
        if GeminiProvider._is_key_problem(response):
            return "Google didn't accept your key. Check it on the Settings page."
        if response.status_code == 429:
            return ("You've used today's free Google feelings. Try again tomorrow, "
                    "or use a free voice for now.")
        return f"Google error {response.status_code}: {GeminiProvider._message(response)[:200]}"

    @staticmethod
    def _audio_from(response):
        try:
            inline = response.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
            audio = base64.b64decode(inline["data"])
        except (KeyError, IndexError, ValueError, TypeError) as error:
            raise ProviderError("Google sent back no audio. Try shorter text or another tone.") from error
        if audio[:4] == b"RIFF":
            return wav_to_mp3(audio)
        rate = 24000  # raw sound, e.g. mimeType "audio/L16;codec=pcm;rate=24000"
        for piece in inline.get("mimeType", "").split(";"):
            if piece.strip().startswith("rate="):
                rate = int(piece.split("=")[1])
        return pcm16_to_mp3(audio, rate)

    def synthesize(self, text, voice, accent, tone="neutral", speed=1.0):
        if not self.is_ready():
            raise ProviderError("Add your Google key on the Settings page to use tones.")
        style = self.style_text(accent, tone, speed)
        today = date.today()
        if self._used_up_day != today:  # a new day: every free limit starts again
            self._used_up_day, self._used_up = today, set()

        last = None
        for model in self.models:
            if model in self._used_up:
                continue
            for modern in (True, False):
                response = self._post(model, self._body(text, voice, style, modern))
                if response.ok:
                    return self._audio_from(response)
                last = response
                if self._is_key_problem(response):
                    raise ProviderError(self._explain(response))
                if response.status_code in (403, 404, 429):
                    # used up today, not free, or doesn't exist: try the next model
                    self._used_up.add(model)
                    break
        if last is not None and last.status_code in (403, 404, 429):
            raise ProviderError(
                "You've used all of today's free Google feelings. They come back tomorrow. "
                "Free voices still work."
            )
        raise ProviderError(self._explain(last) if last is not None else "Google is not available.")

    # ---------- Checking a key on the Settings page ----------

    @staticmethod
    def check_key(api_key):
        """Returns (ok, message). Listing models is free and uses no quota."""
        try:
            response = requests.get(
                MODELS_URL, headers={"x-goog-api-key": api_key.strip()}, timeout=20
            )
        except requests.RequestException:
            return False, "Could not reach Google. Check your internet connection."
        if response.ok:
            return True, "Your key works! Tones are now unlocked. 🎉"
        return False, GeminiProvider._explain(response)
