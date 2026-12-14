"""
Cat voices 🐱: fun sound effects made on your computer (free, no internet).

  "cat"     a higher, cartoon-cat voice, with a meow at the start and the end
  "kitten"  an even higher, tiny kitten voice, with meows
  "meow"    cat language: every word becomes a meow!

The meows change with the feeling: happy chirps, sad long mews, angry hisses,
calm purrs and more. Everything is made with maths (no sound files).
"""

import zlib

import miniaudio
import numpy as np

from services.audio import float_to_mp3

RATE = 24000

EFFECTS = {
    "none":   {"label": "Normal voice", "emoji": "🗣️"},
    "cat":    {"label": "Cat voice",    "emoji": "😺"},
    "kitten": {"label": "Kitten voice", "emoji": "🐱"},
    "meow":   {"label": "Pure meow",    "emoji": "🐾"},
}
PITCH = {"cat": 1.32, "kitten": 1.6}


# ---------------------------------------------------------------------------
# Reading audio
# ---------------------------------------------------------------------------

def decode(audio_bytes):
    """Any MP3 or WAV from a voice service -> mono float samples at RATE."""
    decoded = miniaudio.decode(audio_bytes, output_format=miniaudio.SampleFormat.SIGNED16,
                               nchannels=1, sample_rate=RATE)
    return np.frombuffer(decoded.samples, dtype=np.int16).astype(np.float32) / 32768


# ---------------------------------------------------------------------------
# Changing the pitch without changing the speed (WSOLA + resampling)
# ---------------------------------------------------------------------------

def time_stretch(x, factor, frame=1024, hop_out=256, tolerance=256):
    """Make the sound `factor` times longer without changing its pitch."""
    if len(x) < frame * 2:
        return x
    hop_in = hop_out / factor
    window = np.hanning(frame).astype(np.float32)
    padded = np.concatenate([np.zeros(tolerance, np.float32), x, np.zeros(frame + 2 * tolerance, np.float32)])
    frames = int((len(x) - frame) / hop_in)
    out = np.zeros(frames * hop_out + frame, np.float32)
    norm = np.zeros_like(out)
    previous = tolerance
    for k in range(frames):
        ideal = int(k * hop_in) + tolerance
        if k == 0:
            best = ideal
        else:
            # Find the piece that joins most smoothly onto the last one.
            target = padded[previous + hop_out: previous + hop_out + frame: 4]
            region = padded[ideal - tolerance: ideal + tolerance + frame: 4]
            corr = np.correlate(region, target, mode="valid")
            best = ideal - tolerance + int(np.argmax(corr)) * 4
        start = k * hop_out
        out[start: start + frame] += padded[best: best + frame] * window
        norm[start: start + frame] += window
        previous = best
    return out / np.maximum(norm, 1e-3)


def pitch_shift(x, factor):
    """Higher voice (factor > 1), same speed."""
    stretched = time_stretch(x, factor)
    positions = np.linspace(0, len(stretched) - 1, num=max(1, int(len(stretched) / factor)))
    return np.interp(positions, np.arange(len(stretched)), stretched).astype(np.float32)


# ---------------------------------------------------------------------------
# Making meows, purrs and hisses
# ---------------------------------------------------------------------------

# Mouth shapes (formants in Hz, scaled up for a small cat mouth)
VOWELS = {"m": (300, 1000), "i": (350, 2400), "e": (500, 2000), "a": (800, 1300),
          "o": (550, 900), "u": (350, 800)}


def _envelope(n, attack=0.03, release=0.08):
    env = np.ones(n, np.float32)
    a, r = min(n // 2, int(attack * RATE)), min(n // 2, int(release * RATE))
    if a:
        env[:a] = np.linspace(0, 1, a)
    if r:
        env[-r:] = np.linspace(1, 0, r) ** 1.5
    return env


def meow(duration=0.5, pitches=(600, 850, 500), vowels="mia", vibrato=0.015, vib_rate=6.0,
         loud=0.5, whisper=False, trill=0.0, seed=0):
    """One meow. `pitches` = start, peak, end. `vowels` = mouth shapes in order."""
    n = max(1, int(duration * RATE))
    t = np.arange(n) / RATE
    rng = np.random.default_rng(seed)

    # pitch: rise to the peak (35% of the way), then fall
    knots = np.array([0, 0.35, 1.0]) * duration
    f0 = np.interp(t, knots, pitches) * (1 + vibrato * np.sin(2 * np.pi * vib_rate * t))
    phase = 2 * np.pi * np.cumsum(f0) / RATE

    # mouth shape moves through the vowels
    shapes = np.array([VOWELS[v] for v in vowels], dtype=np.float32) * 1.6
    stops = np.linspace(0, duration, len(vowels))
    f1 = np.interp(t, stops, shapes[:, 0])
    f2 = np.interp(t, stops, shapes[:, 1])

    sound = np.zeros(n, np.float32)
    if whisper:
        noise = rng.standard_normal(n).astype(np.float32)
        for formant, width in ((f1, 250), (f2, 400)):
            centre = float(np.mean(formant))
            spectrum = np.fft.rfft(noise)
            freqs = np.fft.rfftfreq(n, 1 / RATE)
            spectrum *= 1 / (1 + ((freqs - centre) / width) ** 2)
            sound += np.fft.irfft(spectrum, n).astype(np.float32)
    else:
        for k in range(1, 24):
            fk = k * f0
            gain = 1 / (1 + ((fk - f1) / 180) ** 2) + 0.7 / (1 + ((fk - f2) / 300) ** 2) + 0.02
            gain = np.where(fk < RATE / 2 - 500, gain, 0)
            sound += (gain / k ** 0.6) * np.sin(k * phase)
        sound += 0.02 * rng.standard_normal(n).astype(np.float32)  # a little breath
    if trill:
        sound *= 1 - trill * (0.5 + 0.5 * np.sin(2 * np.pi * 28 * t)) * (t < duration * 0.4)

    sound *= _envelope(n)
    peak = np.max(np.abs(sound)) or 1
    return (loud * sound / peak).astype(np.float32)


def purr(duration=1.2, loud=0.35, seed=1):
    n = int(duration * RATE)
    t = np.arange(n) / RATE
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal(n).astype(np.float32)
    spectrum = np.fft.rfft(noise)
    freqs = np.fft.rfftfreq(n, 1 / RATE)
    spectrum *= 1 / (1 + (freqs / 300) ** 4)  # keep the low rumble
    rumble = np.fft.irfft(spectrum, n).astype(np.float32)
    pulses = (0.5 + 0.5 * np.sin(2 * np.pi * 24 * t)) ** 2  # ~24 purrs a second
    breath = 0.65 + 0.35 * np.sin(2 * np.pi * 0.9 * t)       # in and out
    sound = rumble * pulses * breath * _envelope(n, 0.15, 0.25)
    return (loud * sound / (np.max(np.abs(sound)) or 1)).astype(np.float32)


def hiss(duration=0.6, loud=0.35, seed=2):
    n = int(duration * RATE)
    rng = np.random.default_rng(seed)
    spectrum = np.fft.rfft(rng.standard_normal(n))
    freqs = np.fft.rfftfreq(n, 1 / RATE)
    spectrum *= np.clip((freqs - 2500) / 2500, 0, 1)  # only the high "sss"
    sound = np.fft.irfft(spectrum, n).astype(np.float32) * _envelope(n, 0.02, 0.2)
    return (loud * sound / (np.max(np.abs(sound)) or 1)).astype(np.float32)


def silence(seconds):
    return np.zeros(int(seconds * RATE), np.float32)


def mood_sound(tone, seed=0):
    """The cat sound for each feeling."""
    if tone == "cheerful" or tone == "friendly":
        return np.concatenate([meow(0.28, (750, 1050, 980), "mie", trill=0.6, seed=seed), silence(0.06),
                               meow(0.22, (850, 1150, 1050), "ie", seed=seed + 1)])
    if tone == "excited":
        return np.concatenate([meow(0.24, (850, 1250, 1100), "mia", seed=seed), silence(0.05),
                               meow(0.24, (900, 1300, 1150), "mia", seed=seed + 1), silence(0.05),
                               meow(0.3, (950, 1400, 1250), "ia", seed=seed + 2)])
    if tone == "calm":
        return purr(1.3)
    if tone == "serious":
        return meow(0.5, (420, 520, 380), "mau", vibrato=0.008, seed=seed)
    if tone == "sad":
        return meow(1.0, (720, 680, 400), "miau", vibrato=0.03, vib_rate=5, loud=0.4, seed=seed)
    if tone == "angry":
        return np.concatenate([meow(0.45, (300, 360, 260), "mao", vibrato=0.06, vib_rate=30, seed=seed),
                               silence(0.05), hiss(0.6)])
    if tone == "surprised":
        return meow(0.35, (550, 700, 1250), "mie", seed=seed)
    if tone == "nervous":
        return meow(0.6, (650, 760, 600), "mia", vibrato=0.06, vib_rate=11, loud=0.35, seed=seed)
    if tone == "whisper":
        return meow(0.45, (600, 800, 550), "mia", whisper=True, loud=0.3, seed=seed)
    if tone == "story":
        return meow(0.6, (580, 820, 520), "miau", seed=seed)
    return meow(0.5, (600, 850, 520), "mia", seed=seed)  # neutral or your own feeling


# ---------------------------------------------------------------------------
# Cat language: one meow for every word
# ---------------------------------------------------------------------------

MOOD_PITCH = {"sad": 0.75, "serious": 0.75, "angry": 0.55, "excited": 1.3, "cheerful": 1.15,
              "friendly": 1.1, "surprised": 1.2, "calm": 0.9, "whisper": 1.0, "nervous": 1.05}


def cat_language(text, tone="neutral", speed=1.0):
    words = text.split()[:120]
    base = 650 * MOOD_PITCH.get(tone, 1.0)
    pieces = []
    for i, word in enumerate(words):
        seed = zlib.crc32(word.lower().encode())
        letters = sum(c.isalpha() for c in word) or 1
        length = min(0.5, 0.14 + 0.035 * letters) / speed
        wobble = 0.85 + (seed % 30) / 100  # each word has its own little tune
        start, peak, end = base * wobble, base * wobble * 1.3, base * wobble * 0.85
        if tone in ("sad", "serious"):
            peak, end = start * 1.05, start * 0.7
        if word.endswith("?"):
            end = peak * 1.25  # questions go up
        vowels = ("mia", "mau", "mie", "meo", "mio")[seed % 5]
        pieces.append(meow(length, (start, peak, end), vowels,
                           vibrato=0.06 if tone == "nervous" else 0.015,
                           vib_rate=11 if tone == "nervous" else 6,
                           whisper=tone == "whisper", loud=0.3 if tone == "whisper" else 0.45,
                           trill=0.5 if tone in ("cheerful", "friendly") and i % 3 == 0 else 0,
                           seed=seed))
        if word[-1:] in ".!?":
            pieces.append(silence(0.3 / speed))
        elif word[-1:] in ",;:":
            pieces.append(silence(0.15 / speed))
        else:
            pieces.append(silence(0.05 / speed))
    if not pieces:
        pieces.append(mood_sound(tone))
    if tone == "angry":
        pieces += [silence(0.1), hiss(0.6)]
    if tone == "calm":
        pieces += [silence(0.1), purr(1.2)]
    return np.concatenate(pieces)


# ---------------------------------------------------------------------------
# Putting it together
# ---------------------------------------------------------------------------

def apply_effect(effect, audio_bytes, text, tone="neutral", speed=1.0):
    """Return MP3 bytes with the cat effect added (or the original if 'none')."""
    if effect not in PITCH and effect != "meow":
        return audio_bytes
    if effect == "meow":
        sound = cat_language(text, tone, speed)
    else:
        voice = pitch_shift(decode(audio_bytes), PITCH[effect])
        cat_tone = tone if tone in MOOD_PITCH or tone in ("story", "neutral") else "neutral"
        hello = mood_sound(cat_tone, seed=1)
        if effect == "kitten":
            hello = pitch_shift(hello, 1.25) if len(hello) > 2048 else hello
        bye = mood_sound(cat_tone, seed=7)
        sound = np.concatenate([hello * 0.8, silence(0.15), voice, silence(0.2), bye * 0.8])
    peak = np.max(np.abs(sound)) or 1
    return float_to_mp3(sound * (0.9 / peak), RATE)
