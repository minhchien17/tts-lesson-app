"""
Fish Audio: voices with feelings and a huge library of accented voices.

- Needs a free Fish Audio account and API key (paste it on the Settings page).
- Uses the free "s3-pro-free" model (no daily cap, "fair use").
- 49 feelings: the app adds a cue like [happy] in front of your text.
- You choose voices from Fish's library on the Settings page, for example
  "Vietnamese English" or "Indian accent", and add them to your app.

Docs: https://docs.fish.audio
"""

import re

import requests

from .base import TONES, BaseProvider, ProviderError, Voice

API = "https://api.fish.audio"
FREE_MODEL = "s3-pro-free"

# The words Fish understands for each tone in the app.
TONE_CUES = {
    "neutral": "", "cheerful": "[happy]", "excited": "[excited]", "calm": "[calm]",
    "serious": "[serious]", "sad": "[sad]", "friendly": "[friendly]", "angry": "[angry]",
    "surprised": "[surprised]", "nervous": "[nervous]", "whisper": "[whispering]",
    "story": "[storytelling]",
}


class FishProvider(BaseProvider):
    key = "fish"
    label = "Fish Audio (feelings + accents)"
    needs_internet = True

    def __init__(self, api_key, saved_voices=None):
        self.api_key = (api_key or "").strip()
        # Voices the teacher added on the Settings page:
        # [{"id", "name", "gender", "accent", "description"}]
        self.saved_voices = saved_voices or []

    def is_ready(self):
        return bool(self.api_key)

    def _headers(self, extra=None):
        headers = {"Authorization": f"Bearer {self.api_key}"}
        headers.update(extra or {})
        return headers

    def list_voices(self):
        return [
            Voice(id=v["id"], name=v["name"], gender=v.get("gender", "Female"),
                  accents=[v.get("accent", "en-US")], provider=self.key, tones=list(TONES),
                  description=v.get("description", "From Fish Audio"), recommended=True,
                  custom_tone=True)
            for v in self.saved_voices
        ]

    @staticmethod
    def add_cue(text, tone):
        cue = TONE_CUES.get(tone)
        if cue is None:  # the teacher typed their own feeling
            words = " ".join(tone.replace("[", "").replace("]", "").split())[:60]
            cue = f"[{words}]" if words else ""
        return f"{cue} {text}".strip()

    @staticmethod
    def _explain(response):
        try:
            message = response.json().get("message", "") or response.text[:200]
        except ValueError:
            message = response.text[:200]
        if response.status_code in (401, 403):
            return "Fish Audio didn't accept your key. Check it on the Settings page."
        if response.status_code == 402:
            return "Fish Audio says your free use is finished for now. Try again later."
        if response.status_code == 429:
            return "Fish Audio is busy. Wait a minute and try again."
        return f"Fish Audio error {response.status_code}: {message[:200]}"

    def synthesize(self, text, voice, accent, tone="neutral", speed=1.0):
        if not self.is_ready():
            raise ProviderError("Add your free Fish Audio key on the Settings page to use this voice.")
        body = {
            "text": self.add_cue(text, tone),
            "reference_id": voice.id,
            "format": "mp3",
            "mp3_bitrate": 128,
            "prosody": {"speed": speed},
        }
        try:
            response = requests.post(
                f"{API}/v1/tts", json=body, timeout=180,
                headers=self._headers({"model": FREE_MODEL, "Content-Type": "application/json"}),
            )
        except requests.RequestException as error:
            raise ProviderError("Could not reach Fish Audio. Check your internet connection.") from error
        if not response.ok:
            raise ProviderError(self._explain(response))
        if not response.content or "json" in response.headers.get("Content-Type", ""):
            raise ProviderError("Fish Audio sent back no audio. Please try again.")
        return response.content

    # ---------- Settings page: checking the key and finding voices ----------

    def search_voices(self, query, page_size=12):
        """Search Fish's public voice library, e.g. 'Vietnamese English'."""
        params = {"page_size": page_size, "sort_by": "task_count", "title": query or None}
        try:
            response = requests.get(f"{API}/model", params=params, timeout=30,
                                    headers=self._headers())
        except requests.RequestException as error:
            raise ProviderError("Could not reach Fish Audio. Check your internet connection.") from error
        if not response.ok:
            raise ProviderError(self._explain(response))
        results = []
        for item in response.json().get("items", []):
            if item.get("type") not in (None, "tts"):
                continue
            samples = item.get("samples") or []
            tags = [str(t) for t in item.get("tags") or []]
            words = set(re.findall(r"[a-z]+", " ".join(
                [item.get("title", ""), item.get("description", "")] + tags).lower()))
            is_male = words & {"male", "man", "boy", "guy", "gentleman"}
            is_female = words & {"female", "woman", "girl", "lady"}
            gender = "Male" if is_male and not is_female else "Female"
            results.append({
                "id": item["_id"],
                "title": item.get("title", "Voice"),
                "description": (item.get("description") or "")[:160],
                "tags": tags[:6],
                "languages": item.get("languages") or [],
                "sample": samples[0].get("audio") if samples else "",
                "uses": item.get("task_count", 0),
                "gender_guess": gender,
            })
        return results

    @staticmethod
    def check_key(api_key):
        """Returns (ok, message)."""
        try:
            response = requests.get(f"{API}/model", params={"page_size": 1, "self": "true"},
                                    headers={"Authorization": f"Bearer {api_key.strip()}"},
                                    timeout=20)
        except requests.RequestException:
            return False, "Could not reach Fish Audio. Check your internet connection."
        if response.ok:
            return True, "Your Fish Audio key works! Now add some voices below. 🎉"
        return False, FishProvider._explain(response)
