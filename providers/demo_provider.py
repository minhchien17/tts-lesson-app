"""
Demo mode: no API key needed.

It does NOT speak. It makes a short beep so you can check that the app,
the database and the search work before you set up a real voice service.
"""

import io
import math
import struct
import wave

from .base import BaseProvider, Voice


class DemoProvider(BaseProvider):
    key = "demo"
    label = "Demo mode (beeps only, no real voice)"
    file_extension = "wav"

    def list_voices(self):
        tones = ["neutral", "cheerful", "serious", "excited", "calm", "sad"]
        return [
            Voice("demo-us-female", "Demo Anna", "Female", "en-US", tones),
            Voice("demo-us-male", "Demo Ben", "Male", "en-US", tones),
            Voice("demo-gb-female", "Demo Clare", "Female", "en-GB", tones),
            Voice("demo-gb-male", "Demo David", "Male", "en-GB", tones),
            Voice("demo-au-female", "Demo Emma", "Female", "en-AU", tones),
            Voice("demo-au-male", "Demo Finn", "Male", "en-AU", tones),
        ]

    def synthesize(self, text, voice_id, tone="neutral", speed=1.0):
        sample_rate = 16000
        seconds = min(3.0, 0.3 + len(text) / 200) / max(speed, 0.1)
        pitch = 440 if "female" in voice_id else 220
        frames = bytearray()
        for i in range(int(sample_rate * seconds)):
            value = int(8000 * math.sin(2 * math.pi * pitch * i / sample_rate))
            frames += struct.pack("<h", value)
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(bytes(frames))
        return buffer.getvalue()
