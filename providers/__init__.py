"""
The voice services the app knows about.

To add a new service, import it here and add it in build_providers().
"""

from .base import ACCENTS, TONES, BaseProvider, ProviderError, Voice
from .demo_provider import DemoProvider
from .gemini_provider import GeminiProvider
from .kokoro_provider import KokoroProvider


def build_providers(config, settings):
    """Return every voice service, in the order they appear in the app."""
    providers = [
        KokoroProvider(config.MODELS_DIR),
        GeminiProvider(settings.get("gemini_api_key") or config.GEMINI_API_KEY),
    ]
    if config.DEMO_MODE:
        providers.append(DemoProvider())
    # Add new services here, for example:
    # providers.append(ElevenLabsProvider(settings.get("elevenlabs_api_key")))
    return {provider.key: provider for provider in providers}


__all__ = ["ACCENTS", "TONES", "BaseProvider", "ProviderError", "Voice", "build_providers",
           "DemoProvider", "GeminiProvider", "KokoroProvider"]
