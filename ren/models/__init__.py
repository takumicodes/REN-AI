"""Model provider factory and abstraction package."""

import os
from typing import Optional
from ren.models.provider import ModelProvider
from ren.models.ollama_provider import OllamaProvider
from ren.models.mock_provider import MockProvider
from ren.models.cloud_provider import CloudModelProvider
from ren.config.settings import settings

_default_provider: Optional[ModelProvider] = None


def get_model_provider(force_provider: Optional[str] = None) -> ModelProvider:
    """Returns or creates the configured ModelProvider singleton."""
    global _default_provider
    provider_type = (force_provider or settings.MODEL.PROVIDER).lower()

    if _default_provider is None or force_provider is not None:
        if provider_type == "mock":
            _default_provider = MockProvider()
        elif provider_type in ("gemini", "google", "openai", "openrouter", "groq", "cloud"):
            _default_provider = CloudModelProvider(provider_type=provider_type)
        elif settings.IS_CLOUD and (os.getenv("GEMINI_API_KEY") or os.getenv("OPENAI_API_KEY")) and provider_type == "ollama":
            # In cloud environment with API keys, auto-route to cloud provider
            _default_provider = CloudModelProvider()
        else:
            _default_provider = OllamaProvider()

    return _default_provider


def set_model_provider(provider: ModelProvider):
    """Overrides the global provider singleton (useful for testing)."""
    global _default_provider
    _default_provider = provider


__all__ = [
    "ModelProvider",
    "OllamaProvider",
    "MockProvider",
    "CloudModelProvider",
    "get_model_provider",
    "set_model_provider",
]
