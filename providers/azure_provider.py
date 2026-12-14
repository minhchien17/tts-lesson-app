"""
Microsoft Azure AI Speech.

Free tier: 500,000 characters per month.
Needs AZURE_SPEECH_KEY and AZURE_SPEECH_REGION in your .env file.
"""

from xml.sax.saxutils import escape, quoteattr

import requests

from .base import ACCENTS, BaseProvider, ProviderError, Voice


class AzureProvider(BaseProvider):
    key = "azure"
    label = "Microsoft Azure AI Speech"
    file_extension = "mp3"

    def __init__(self, api_key, region):
        if not api_key or not region:
            raise ProviderError(
                "Azure needs AZURE_SPEECH_KEY and AZURE_SPEECH_REGION in the .env file."
            )
        self.api_key = api_key
        self.region = region
        self.base_url = f"https://{region}.tts.speech.microsoft.com"
        self._voices = None  # remembered after the first download

    def _headers(self, extra=None):
        headers = {
            "Ocp-Apim-Subscription-Key": self.api_key,
            "User-Agent": "tts-lesson-app",
        }
        headers.update(extra or {})
        return headers

    def list_voices(self):
        if self._voices is not None:
            return self._voices
        try:
            response = requests.get(
                f"{self.base_url}/cognitiveservices/voices/list",
                headers=self._headers(),
                timeout=30,
            )
        except requests.RequestException as error:
            raise ProviderError(f"Could not reach Azure: {error}") from error
        if response.status_code == 401:
            raise ProviderError("Azure refused the key. Check AZURE_SPEECH_KEY and AZURE_SPEECH_REGION.")
        if not response.ok:
            raise ProviderError(f"Azure error {response.status_code}: {response.text[:200]}")

        voices = []
        for item in response.json():
            locale = item.get("Locale")
            if locale not in ACCENTS:
                continue
            # Skip special voices (multilingual, HD, etc.) to keep the list simple.
            short_name = item.get("ShortName", "")
            if not short_name.endswith("Neural") or "Multilingual" in short_name:
                continue
            styles = [s for s in item.get("StyleList", []) if s]
            voices.append(
                Voice(
                    id=short_name,
                    name=item.get("DisplayName") or item.get("LocalName") or short_name,
                    gender=item.get("Gender", "Unknown"),
                    accent=locale,
                    tones=["neutral"] + sorted(styles),
                )
            )
        # Voices with the most tones first, then by name.
        voices.sort(key=lambda v: (v.accent, -len(v.tones), v.name))
        self._voices = voices
        return voices

    def _build_ssml(self, text, voice_id, tone, speed):
        locale = "-".join(voice_id.split("-")[:2])
        rate = f"{round((speed - 1) * 100):+d}%"
        body = f"<prosody rate={quoteattr(rate)}>{escape(text)}</prosody>"
        if tone and tone != "neutral":
            body = f"<mstts:express-as style={quoteattr(tone)}>{body}</mstts:express-as>"
        return (
            '<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" '
            'xmlns:mstts="https://www.w3.org/2001/mstts" '
            f"xml:lang={quoteattr(locale)}>"
            f"<voice name={quoteattr(voice_id)}>{body}</voice></speak>"
        )

    def synthesize(self, text, voice_id, tone="neutral", speed=1.0):
        ssml = self._build_ssml(text, voice_id, tone, speed)
        try:
            response = requests.post(
                f"{self.base_url}/cognitiveservices/v1",
                headers=self._headers({
                    "Content-Type": "application/ssml+xml",
                    "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
                }),
                data=ssml.encode("utf-8"),
                timeout=60,
            )
        except requests.RequestException as error:
            raise ProviderError(f"Could not reach Azure: {error}") from error
        if response.status_code == 401:
            raise ProviderError("Azure refused the key. Check AZURE_SPEECH_KEY and AZURE_SPEECH_REGION.")
        if response.status_code == 429:
            raise ProviderError("Too many requests to Azure. Wait a minute and try again.")
        if not response.ok or not response.content:
            raise ProviderError(f"Azure error {response.status_code}: {response.text[:200]}")
        return response.content
