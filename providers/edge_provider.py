"""
Edge voices: free voices with many English accents, no account needed.

- 11 accents, including the IELTS ones (British, American, Australian,
  New Zealand, Canadian) and Asian ones (Indian, Singaporean, Filipino,
  Hong Kong).
- Needs internet. Neutral tone only (no feelings).
- Uses the "Read aloud" voices built into the Microsoft Edge browser, through
  the open-source edge-tts library (https://github.com/rany2/edge-tts).
  This is not an official service, so it could stop working one day.
"""

import asyncio

from .base import BaseProvider, ProviderError, Voice

# (voice id, name, gender, accent, description, recommended)
VOICES = [
    ("en-GB-SoniaNeural",   "Sonia",   "Female", "en-GB", "Clear and friendly", True),
    ("en-GB-RyanNeural",    "Ryan",    "Male",   "en-GB", "Bright and natural", True),
    ("en-GB-LibbyNeural",   "Libby",   "Female", "en-GB", "Warm", False),
    ("en-GB-ThomasNeural",  "Thomas",  "Male",   "en-GB", "Calm", False),
    ("en-GB-MaisieNeural",  "Maisie",  "Female", "en-GB", "Child", False),
    ("en-US-AvaNeural",     "Ava",     "Female", "en-US", "Expressive and caring", True),
    ("en-US-AndrewNeural",  "Andrew",  "Male",   "en-US", "Warm and confident", True),
    ("en-US-EmmaNeural",    "Emma",    "Female", "en-US", "Cheerful and clear", False),
    ("en-US-BrianNeural",   "Brian",   "Male",   "en-US", "Casual", False),
    ("en-US-JennyNeural",   "Jenny",   "Female", "en-US", "Friendly", False),
    ("en-US-GuyNeural",     "Guy",     "Male",   "en-US", "Newsreader", False),
    ("en-US-AnaNeural",     "Ana",     "Female", "en-US", "Child", False),
    ("en-AU-NatashaNeural", "Natasha", "Female", "en-AU", "Friendly", True),
    ("en-AU-WilliamNeural", "William", "Male",   "en-AU", "Relaxed", True),
    ("en-NZ-MollyNeural",   "Molly",   "Female", "en-NZ", "Bright", True),
    ("en-NZ-MitchellNeural", "Mitchell", "Male", "en-NZ", "Easy-going", True),
    ("en-CA-ClaraNeural",   "Clara",   "Female", "en-CA", "Clear", True),
    ("en-CA-LiamNeural",    "Liam",    "Male",   "en-CA", "Friendly", True),
    ("en-IE-EmilyNeural",   "Emily",   "Female", "en-IE", "Gentle", True),
    ("en-IE-ConnorNeural",  "Connor",  "Male",   "en-IE", "Warm", True),
    ("en-ZA-LeahNeural",    "Leah",    "Female", "en-ZA", "Clear", True),
    ("en-ZA-LukeNeural",    "Luke",    "Male",   "en-ZA", "Steady", True),
    ("en-IN-NeerjaNeural",  "Neerja",  "Female", "en-IN", "Clear and polite", True),
    ("en-IN-PrabhatNeural", "Prabhat", "Male",   "en-IN", "Calm", True),
    ("en-SG-LunaNeural",    "Luna",    "Female", "en-SG", "Bright", True),
    ("en-SG-WayneNeural",   "Wayne",   "Male",   "en-SG", "Friendly", True),
    ("en-PH-RosaNeural",    "Rosa",    "Female", "en-PH", "Warm", True),
    ("en-PH-JamesNeural",   "James",   "Male",   "en-PH", "Clear", True),
    ("en-HK-YanNeural",     "Yan",     "Female", "en-HK", "Gentle", True),
    ("en-HK-SamNeural",     "Sam",     "Male",   "en-HK", "Steady", True),
]


class EdgeProvider(BaseProvider):
    key = "edge"
    label = "Free voices (online, many accents)"
    needs_internet = True

    def list_voices(self):
        return [
            Voice(id=vid, name=name, gender=gender, accents=[accent], provider=self.key,
                  tones=["neutral"], description=desc, recommended=rec)
            for vid, name, gender, accent, desc, rec in VOICES
        ]

    @staticmethod
    def rate_text(speed):
        return f"{round((speed - 1) * 100):+d}%"

    async def _speak(self, text, voice_id, speed):
        import edge_tts  # imported here so the app starts quickly

        communicate = edge_tts.Communicate(text, voice_id, rate=self.rate_text(speed))
        audio = bytearray()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio.extend(chunk["data"])
        return bytes(audio)

    def synthesize(self, text, voice, accent, tone="neutral", speed=1.0):
        try:
            audio = asyncio.run(self._speak(text, voice.id, speed))
        except Exception as error:
            raise ProviderError(
                "Couldn't reach the online free voices. Check your internet, "
                "or use an offline free voice (American or British). "
                f"({type(error).__name__})"
            ) from error
        if not audio:
            raise ProviderError("The online free voice sent back no audio. Please try again.")
        return audio  # already MP3
