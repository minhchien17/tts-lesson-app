"""
The list of voice services the app knows about.

To add a new service, import it here and add one line to build_provider().
"""

from .base import ACCENTS, BaseProvider, ProviderError, Voice
from .azure_provider import AzureProvider
from .demo_provider import DemoProvider


def build_provider(config):
    """Create the voice service chosen in the .env file (TTS_PROVIDER)."""
    name = config.TTS_PROVIDER
    if name == "azure":
        return AzureProvider(config.AZURE_SPEECH_KEY, config.AZURE_SPEECH_REGION)
    if name == "demo":
        return DemoProvider()
    # Add new services here, for example:
    # if name == "google":
    #     return GoogleProvider(config.GOOGLE_API_KEY)
    raise ProviderError(f"Unknown TTS_PROVIDER '{name}'. Use 'azure' or 'demo'.")


__all__ = ["ACCENTS", "BaseProvider", "ProviderError", "Voice", "build_provider"]
