"""
The voice services the app knows about.

To add a new service, import it here and add it in build_providers().
"""

from .base import ACCENT_GROUPS, ACCENTS, TONES, BaseProvider, ProviderError, Voice
from .demo_provider import DemoProvider
from .edge_provider import EdgeProvider
from .fish_provider import FishProvider
from .gemini_provider import GeminiProvider
from .kokoro_provider import KokoroProvider


def build_providers(config, settings):
    """Return every voice service, in the order they appear in the app."""
    providers = [
        KokoroProvider(config.MODELS_DIR),
        EdgeProvider(),
        GeminiProvider(settings.get("gemini_api_key") or config.GEMINI_API_KEY),
        FishProvider(settings.get("fish_api_key") or config.FISH_API_KEY,
                     settings.get("fish_voices", [])),
    ]
    if config.DEMO_MODE:
        providers.append(DemoProvider())
    # Add new services here, for example:
    # providers.append(ElevenLabsProvider(settings.get("elevenlabs_api_key")))
    return {provider.key: provider for provider in providers}


__all__ = ["ACCENT_GROUPS", "ACCENTS", "EdgeProvider", "FishProvider", "TONES", "BaseProvider", "ProviderError", "Voice", "build_providers",
           "DemoProvider", "GeminiProvider", "KokoroProvider"]
