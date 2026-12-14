"""Small helpers to turn raw sound into MP3 files."""

import io
import wave

import lameenc
import numpy as np


def pcm16_to_mp3(pcm_bytes, sample_rate, channels=1):
    encoder = lameenc.Encoder()
    encoder.set_bit_rate(96)
    encoder.set_in_sample_rate(sample_rate)
    encoder.set_channels(channels)
    encoder.set_quality(2)  # 2 = high quality
    return bytes(encoder.encode(pcm_bytes) + encoder.flush())


def float_to_mp3(samples, sample_rate):
    """Samples between -1.0 and 1.0 (what Kokoro gives us) to MP3."""
    samples = np.clip(np.asarray(samples, dtype=np.float32), -1.0, 1.0)
    pcm = (samples * 32767).astype("<i2").tobytes()
    return pcm16_to_mp3(pcm, sample_rate)


def wav_to_mp3(wav_bytes):
    with wave.open(io.BytesIO(wav_bytes), "rb") as wav:
        if wav.getsampwidth() != 2:
            raise ValueError("Only 16-bit audio is supported.")
        return pcm16_to_mp3(
            wav.readframes(wav.getnframes()), wav.getframerate(), wav.getnchannels()
        )


def silence(seconds, sample_rate):
    return np.zeros(int(seconds * sample_rate), dtype=np.float32)
