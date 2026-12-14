"""
The "rules" every voice service must follow.

To add a new voice service (for example Google or ElevenLabs):
  1. Make a new file in this folder, e.g. providers/google_provider.py
  2. Write a class that inherits from BaseProvider and fills in
     list_voices() and synthesize().
  3. Register it in providers/__init__.py
Nothing else in the app needs to change.
"""

from dataclasses import dataclass, field, asdict


# Friendly names for accents shown in the app.
ACCENTS = {
    "en-US": "American (US)",
    "en-GB": "British (UK)",
    "en-AU": "Australian (AU)",
}


@dataclass
class Voice:
    id: str             # the service's own name for the voice, e.g. "en-US-JennyNeural"
    name: str           # a friendly name, e.g. "Jenny"
    gender: str         # "Female" or "Male"
    accent: str         # "en-US", "en-GB" or "en-AU"
    tones: list = field(default_factory=lambda: ["neutral"])  # tones this voice can do

    def to_dict(self):
        data = asdict(self)
        data["accent_name"] = ACCENTS.get(self.accent, self.accent)
        return data


class ProviderError(Exception):
    """Raised when a voice service fails. The message is shown to the user."""


class BaseProvider:
    # A short id used in the database and in .env, e.g. "azure"
    key = "base"
    # A friendly name shown in the app
    label = "Base"
    # The audio file type this service produces, e.g. "mp3" or "wav"
    file_extension = "mp3"

    def list_voices(self):
        """Return a list of Voice objects."""
        raise NotImplementedError

    def synthesize(self, text, voice_id, tone="neutral", speed=1.0):
        """Turn text into audio. Return the audio as bytes."""
        raise NotImplementedError
