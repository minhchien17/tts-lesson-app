"""Makes audio with the chosen voice service and saves it."""

import uuid
from datetime import datetime

from database.db import clean_tags, connect, set_tags
from providers import ProviderError


class SpeechService:
    def __init__(self, provider, config):
        self.provider = provider
        self.config = config
        self.config.AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    def find_voice(self, voice_id):
        for voice in self.provider.list_voices():
            if voice.id == voice_id:
                return voice
        raise ProviderError("Please choose a voice from the list.")

    def create_speech(self, text, voice_id, tone="neutral", speed=1.0, tags=""):
        text = (text or "").strip()
        if not text:
            raise ProviderError("Please type some text first.")
        if len(text) > self.config.MAX_TEXT_LENGTH:
            raise ProviderError(
                f"The text is too long ({len(text)} characters). "
                f"The limit is {self.config.MAX_TEXT_LENGTH}."
            )
        try:
            speed = float(speed)
        except (TypeError, ValueError):
            speed = 1.0
        speed = min(max(speed, 0.5), 1.5)

        voice = self.find_voice(voice_id)
        tone = tone or "neutral"
        if tone not in voice.tones:
            raise ProviderError(f"{voice.name} can't speak in a '{tone}' tone. Pick another tone.")

        audio = self.provider.synthesize(text, voice.id, tone, speed)

        file_name = f"{uuid.uuid4().hex}.{self.provider.file_extension}"
        (self.config.AUDIO_DIR / file_name).write_bytes(audio)

        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with connect(self.config.DATABASE_PATH) as connection:
            cursor = connection.execute(
                """INSERT INTO speeches
                   (text, provider, voice_id, voice_name, gender, accent, tone,
                    speed, audio_file, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (text, self.provider.key, voice.id, voice.name, voice.gender,
                 voice.accent, tone, speed, file_name, created_at),
            )
            speech_id = cursor.lastrowid
            set_tags(connection, speech_id, clean_tags(tags))
        return speech_id
