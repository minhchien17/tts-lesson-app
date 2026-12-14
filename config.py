"""Reads settings from the .env file."""

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    # Which voice service to use: "azure" or "demo"
    TTS_PROVIDER = os.getenv("TTS_PROVIDER", "demo").strip().lower()

    AZURE_SPEECH_KEY = os.getenv("AZURE_SPEECH_KEY", "").strip()
    AZURE_SPEECH_REGION = os.getenv("AZURE_SPEECH_REGION", "").strip()

    # Where the database and audio files are kept
    DATA_DIR = Path(os.getenv("DATA_DIR", BASE_DIR / "data"))
    DATABASE_PATH = DATA_DIR / "speeches.db"
    AUDIO_DIR = DATA_DIR / "audio"

    # Longest text allowed in one speech (protects your free monthly allowance)
    MAX_TEXT_LENGTH = int(os.getenv("MAX_TEXT_LENGTH", "3000"))
