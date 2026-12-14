"""Makes audio with the chosen voice service and saves it."""

import uuid
from datetime import datetime

from database.db import clean_tags, connect, set_tags
from providers import ACCENTS, TONES, ProviderError
from services import cat_voice

# Must match the breed names in static/js/cats.js. Voices get breeds in turn,
# so voices next to each other always look different.
CAT_BREEDS = ["ginger", "persian", "siamese", "mainecoon", "sphynx", "tiger", "bengal",
              "scottish", "russian", "tuxedo", "calico", "british", "ragdoll", "black",
              "lion", "mau"]


class SpeechService:
    def __init__(self, providers, config):
        self.providers = providers  # {"kokoro": KokoroProvider, ...}
        self.config = config
        self.config.AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    def all_voices(self):
        voices = []
        for provider in self.providers.values():
            for voice in provider.list_voices():
                data = voice.to_dict()
                data["ready"] = provider.is_ready()
                data["provider_label"] = provider.label
                data["breed"] = CAT_BREEDS[len(voices) % len(CAT_BREEDS)]
                voices.append(data)
        return voices

    def breeds(self):
        """{"kokoro:bf_emma": "siamese", ...} so saved speeches show the same cat."""
        return {v["key"]: v["breed"] for v in self.all_voices()}

    def find_voice(self, voice_key):
        provider_key, _, voice_id = (voice_key or "").partition(":")
        provider = self.providers.get(provider_key)
        if provider:
            for voice in provider.list_voices():
                if voice.id == voice_id:
                    return provider, voice
        raise ProviderError("Please choose a voice first. 🐱")

    def create_speech(self, text, voice_key, accent="", tone="neutral", speed=1.0, tags="",
                      effect="none"):
        text = (text or "").strip()
        if not text:
            raise ProviderError("Please type some text first. 🐱")
        if len(text) > self.config.MAX_TEXT_LENGTH:
            raise ProviderError(
                f"The text is too long ({len(text)} characters). "
                f"The limit is {self.config.MAX_TEXT_LENGTH}. Try splitting it in two."
            )
        try:
            speed = float(speed)
        except (TypeError, ValueError):
            speed = 1.0
        speed = round(min(max(speed, 0.5), 1.5), 2)

        provider, voice = self.find_voice(voice_key)
        if not provider.is_ready():
            if provider.key == "gemini":
                raise ProviderError("Add your free Google key on the Settings page to use this voice.")
            if provider.key == "fish":
                raise ProviderError("Add your free Fish Audio key on the Settings page to use this voice.")
            raise ProviderError("This voice isn't ready yet. Please wait a moment.")

        accent = accent if accent in voice.accents else voice.accents[0]
        tone = (tone or "neutral").strip()[:120]
        effect = effect if effect in cat_voice.EFFECTS else "none"
        voice_tone = tone
        if tone not in voice.tones and not (voice.custom_tone and tone):
            if effect == "none":
                raise ProviderError(
                    f"{voice.name} can only speak in a neutral tone. "
                    "Pick a ✨ tone voice to use feelings, or try a 🐱 cat voice!"
                )
            voice_tone = "neutral"  # the meows show the feeling instead

        if effect == "meow":
            audio = cat_voice.apply_effect("meow", None, text, tone, speed)  # no voice needed
        else:
            audio = provider.synthesize(text, voice, accent, voice_tone, speed)
            if effect != "none":
                try:
                    audio = cat_voice.apply_effect(effect, audio, text, tone, speed)
                except Exception as error:
                    raise ProviderError(f"The cat voice didn't work this time. ({error})") from error

        file_name = f"{uuid.uuid4().hex}.mp3"
        (self.config.AUDIO_DIR / file_name).write_bytes(audio)

        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with connect(self.config.DATABASE_PATH) as connection:
            cursor = connection.execute(
                """INSERT INTO speeches
                   (text, provider, voice_id, voice_name, gender, accent, tone,
                    speed, effect, audio_file, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (text, provider.key, voice.id, voice.name, voice.gender,
                 accent, tone, speed, effect, file_name, created_at),
            )
            speech_id = cursor.lastrowid
            set_tags(connection, speech_id, clean_tags(tags))
        return speech_id


def tone_label(tone):
    info = TONES.get(tone)
    return f"{info['emoji']} {info['label']}" if info else f"✏️ {tone}"


def effect_label(effect):
    info = cat_voice.EFFECTS.get(effect)
    return f"{info['emoji']} {info['label']}" if info and effect != "none" else ""


def accent_label(accent):
    return ACCENTS.get(accent, accent)
