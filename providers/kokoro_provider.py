"""
Kokoro: free voices that run on your own computer.

- No account, no key, and no internet needed after the first start.
- The first time, the app downloads the voice files (about 200 MB) once.
- American and British voices. Neutral tone only (Kokoro can't do emotions).

Kokoro is open source (Apache 2.0): https://huggingface.co/hexgrad/Kokoro-82M
"""

import threading
from pathlib import Path

import requests

from services.audio import float_to_mp3

from .base import BaseProvider, ProviderError, Voice

MODEL_BASE_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
MODEL_FILES = {
    "kokoro-v1.0.fp16.onnx": 177_464_787,
    "voices-v1.0.bin": 28_214_398,
}

# (id, name, gender, accent, description, recommended)
VOICES = [
    ("af_heart",   "Heart",    "Female", "en-US", "Warm and clear", True),
    ("af_bella",   "Bella",    "Female", "en-US", "Bright and lively", True),
    ("af_nicole",  "Nicole",   "Female", "en-US", "Soft and close", False),
    ("af_sarah",   "Sarah",    "Female", "en-US", "Calm and steady", False),
    ("af_aoede",   "Aoede",    "Female", "en-US", "Gentle", False),
    ("af_kore",    "Kore",     "Female", "en-US", "Confident", False),
    ("am_michael", "Michael",  "Male",   "en-US", "Friendly and clear", True),
    ("am_fenrir",  "Fenrir",   "Male",   "en-US", "Deep and strong", True),
    ("am_puck",    "Puck",     "Male",   "en-US", "Light and playful", False),
    ("am_adam",    "Adam",     "Male",   "en-US", "Relaxed", False),
    ("am_eric",    "Eric",     "Male",   "en-US", "Steady", False),
    ("am_liam",    "Liam",     "Male",   "en-US", "Young and casual", False),
    ("bf_emma",    "Emma",     "Female", "en-GB", "Clear and polite", True),
    ("bf_isabella", "Isabella", "Female", "en-GB", "Warm", True),
    ("bf_alice",   "Alice",    "Female", "en-GB", "Crisp", False),
    ("bf_lily",    "Lily",     "Female", "en-GB", "Soft", False),
    ("bm_george",  "George",   "Male",   "en-GB", "Classic and calm", True),
    ("bm_fable",   "Fable",    "Male",   "en-GB", "Storyteller", True),
    ("bm_lewis",   "Lewis",    "Male",   "en-GB", "Deep", False),
    ("bm_daniel",  "Daniel",   "Male",   "en-GB", "Clear", False),
]


class KokoroProvider(BaseProvider):
    key = "kokoro"
    label = "Free voices (on your computer)"
    needs_internet = False

    def __init__(self, models_dir):
        self.models_dir = Path(models_dir)
        self._engine = None
        self._lock = threading.Lock()
        self._download_thread = None
        self.status = {"state": "missing", "progress": 0, "error": ""}
        if self._files_present():
            self.status = {"state": "ready", "progress": 100, "error": ""}

    # ---------- Getting the voice files ----------

    def _files_present(self):
        return all(
            (self.models_dir / name).exists()
            and (self.models_dir / name).stat().st_size == size
            for name, size in MODEL_FILES.items()
        )

    def is_ready(self):
        return self.status["state"] == "ready"

    def start_download(self):
        """Download the voice files in the background (only the first time)."""
        if self.is_ready() or (self._download_thread and self._download_thread.is_alive()):
            return
        self._download_thread = threading.Thread(target=self._download, daemon=True)
        self._download_thread.start()

    def _download(self):
        self.status = {"state": "downloading", "progress": 0, "error": ""}
        self.models_dir.mkdir(parents=True, exist_ok=True)
        total = sum(MODEL_FILES.values())
        done = 0
        try:
            for name, size in MODEL_FILES.items():
                target = self.models_dir / name
                if target.exists() and target.stat().st_size == size:
                    done += size
                    continue
                partial = target.with_suffix(target.suffix + ".part")
                with requests.get(MODEL_BASE_URL + name, stream=True, timeout=60) as response:
                    response.raise_for_status()
                    with open(partial, "wb") as file:
                        for chunk in response.iter_content(chunk_size=1 << 20):
                            file.write(chunk)
                            done += len(chunk)
                            self.status["progress"] = min(99, int(done * 100 / total))
                if partial.stat().st_size != size:
                    partial.unlink()
                    raise ProviderError(f"The download of {name} was incomplete.")
                partial.replace(target)
            self.status = {"state": "ready", "progress": 100, "error": ""}
        except Exception as error:  # show any problem on the page
            self.status = {
                "state": "error", "progress": 0,
                "error": f"Could not download the free voices. Check your internet and try again. ({error})",
            }

    # ---------- Speaking ----------

    def _get_engine(self):
        with self._lock:
            if self._engine is None:
                if not self.is_ready():
                    raise ProviderError("The free voices are still downloading. Please wait a moment.")
                from kokoro_onnx import Kokoro  # imported here so the app starts quickly

                self._engine = Kokoro(
                    str(self.models_dir / "kokoro-v1.0.fp16.onnx"),
                    str(self.models_dir / "voices-v1.0.bin"),
                )
            return self._engine

    def list_voices(self):
        return [
            Voice(id=vid, name=name, gender=gender, accents=[accent], provider=self.key,
                  tones=["neutral"], description=desc, recommended=rec)
            for vid, name, gender, accent, desc, rec in VOICES
        ]

    def synthesize(self, text, voice, accent, tone="neutral", speed=1.0):
        engine = self._get_engine()
        language = "en-gb" if voice.id.startswith("b") else "en-us"
        try:
            with self._lock:  # one speech at a time keeps memory use low
                samples, sample_rate = engine.create(
                    text, voice=voice.id, speed=speed, lang=language
                )
        except Exception as error:
            raise ProviderError(f"The free voice could not read this text. ({error})") from error
        return float_to_mp3(samples, sample_rate)
