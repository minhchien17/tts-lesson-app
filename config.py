"""
Settings. You don't need to change anything here: the Google key is
added on the app's Settings page. Advanced users can also use a .env file
(see .env.example).
"""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    # Where your speeches, audio and voice files are kept (never uploaded to GitHub)
    DATA_DIR = Path(os.getenv("DATA_DIR", BASE_DIR / "data"))
    DATABASE_PATH = DATA_DIR / "speeches.db"
    AUDIO_DIR = DATA_DIR / "audio"
    MODELS_DIR = DATA_DIR / "models"
    SETTINGS_PATH = DATA_DIR / "settings.json"

    # Optional: a Google key can also be put in .env instead of the Settings page
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
    FISH_API_KEY = os.getenv("FISH_API_KEY", "").strip()

    # Longest text allowed in one speech
    MAX_TEXT_LENGTH = int(os.getenv("MAX_TEXT_LENGTH", "3000"))

    # The address the app opens at: http://localhost:8765
    PORT = int(os.getenv("PORT", "8765"))

    # Beeping test voices (used by the automatic tests)
    DEMO_MODE = os.getenv("TTS_DEMO", "0") == "1"
