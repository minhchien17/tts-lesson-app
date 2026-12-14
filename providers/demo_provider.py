"""
Demo mode, used by the automatic tests: makes a beep, not real speech.
Turn it on with TTS_DEMO=1 in the .env file.
"""

import numpy as np

from services.audio import float_to_mp3

from .base import ACCENTS, TONES, BaseProvider, Voice


class DemoProvider(BaseProvider):
    key = "demo"
    label = "Demo (beeps)"

    def list_voices(self):
        return [
            Voice("anna", "Demo Anna", "Female", ["en-US"], self.key, ["neutral"]),
            Voice("ben", "Demo Ben", "Male", ["en-GB"], self.key, ["neutral"]),
            Voice("cleo", "Demo Cleo", "Female", list(ACCENTS), self.key, list(TONES),
                  custom_tone=True),
        ]

    def synthesize(self, text, voice, accent, tone="neutral", speed=1.0):
        sample_rate = 16000
        seconds = min(2.0, 0.3 + len(text) / 300) / speed
        t = np.arange(int(sample_rate * seconds)) / sample_rate
        return float_to_mp3(0.2 * np.sin(2 * np.pi * 440 * t), sample_rate)
