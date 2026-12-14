"""
The "rules" every voice service must follow.

To add a new voice service (for example ElevenLabs):
  1. Make a new file in this folder, e.g. providers/elevenlabs_provider.py
  2. Write a class that inherits from BaseProvider and fills in
     list_voices() and synthesize().
  3. Add it in providers/__init__.py (build_providers).
Nothing else in the app needs to change.
"""

from dataclasses import asdict, dataclass, field

# Accents shown in the app, in groups.
ACCENT_GROUPS = {
    "IELTS accents": {
        "en-GB": "British",
        "en-US": "American",
        "en-AU": "Australian",
        "en-NZ": "New Zealand",
        "en-CA": "Canadian",
    },
    "More accents": {
        "en-IE": "Irish",
        "en-ZA": "South African",
    },
    "Asian accents": {
        "en-IN": "Indian",
        "en-SG": "Singaporean",
        "en-PH": "Filipino",
        "en-HK": "Hong Kong",
        "en-VN": "Vietnamese",
        "en-CN": "Chinese",
        "en-JP": "Japanese",
        "en-KR": "Korean",
    },
}
ACCENTS = {code: name for group in ACCENT_GROUPS.values() for code, name in group.items()}

# Tones shown in the app, with a friendly emoji and the words we send
# to services that understand descriptions (like Google Gemini).
TONES = {
    "neutral":   {"label": "Neutral",   "emoji": "🙂", "describe": "a clear, natural and neutral"},
    "cheerful":  {"label": "Cheerful",  "emoji": "😊", "describe": "a warm, cheerful and happy"},
    "excited":   {"label": "Excited",   "emoji": "🤩", "describe": "an excited, energetic and enthusiastic"},
    "calm":      {"label": "Calm",      "emoji": "😌", "describe": "a calm, slow and soothing"},
    "serious":   {"label": "Serious",   "emoji": "🧐", "describe": "a serious, formal and focused"},
    "sad":       {"label": "Sad",       "emoji": "😢", "describe": "a sad, quiet and disappointed"},
    "friendly":  {"label": "Friendly",  "emoji": "🤗", "describe": "a friendly and welcoming"},
    "angry":     {"label": "Angry",     "emoji": "😠", "describe": "an angry and annoyed"},
    "surprised": {"label": "Surprised", "emoji": "😲", "describe": "a surprised and amazed"},
    "nervous":   {"label": "Nervous",   "emoji": "😰", "describe": "a nervous and worried"},
    "whisper":   {"label": "Whisper",   "emoji": "🤫", "describe": "a soft whispering"},
    "story":     {"label": "Storyteller", "emoji": "📖", "describe": "a lively storytelling"},
}


@dataclass
class Voice:
    id: str              # the service's own name, e.g. "bf_emma"
    name: str            # a friendly name, e.g. "Emma"
    gender: str          # "Female" or "Male"
    accents: list        # accents this voice can speak, e.g. ["en-GB"]
    provider: str = ""   # filled in by the service, e.g. "kokoro"
    tones: list = field(default_factory=lambda: ["neutral"])
    description: str = ""
    recommended: bool = False
    custom_tone: bool = False  # can the user type their own tone?

    @property
    def key(self):
        """A unique id across all services, e.g. 'kokoro:bf_emma'."""
        return f"{self.provider}:{self.id}"

    def to_dict(self):
        data = asdict(self)
        data["key"] = self.key
        return data


class ProviderError(Exception):
    """Raised when a voice service fails. The message is shown to the user."""


class BaseProvider:
    key = "base"          # short id saved in the database, e.g. "kokoro"
    label = "Base"        # friendly name shown in the app
    needs_internet = False

    def is_ready(self):
        """True when the service can speak right now."""
        return True

    def list_voices(self):
        """Return a list of Voice objects."""
        raise NotImplementedError

    def synthesize(self, text, voice, accent, tone="neutral", speed=1.0):
        """Turn text into audio. Return MP3 audio as bytes."""
        raise NotImplementedError
