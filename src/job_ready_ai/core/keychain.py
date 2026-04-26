from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


SUPPORTED_PROVIDERS = ("openai", "groq", "anthropic", "gemini")
ENV_KEY_NAMES = {
    "openai": "OPENAI_API_KEY",
    "groq": "GROQ_API_KEY",
    "anthropic": "ANTHROPIC_API_KEY",
    "gemini": "GEMINI_API_KEY",
}


@dataclass(frozen=True)
class ProviderKey:
    provider: str
    value: str
    source: str

    @property
    def masked(self) -> str:
        if len(self.value) <= 8:
            return "****"
        return f"{self.value[:4]}...{self.value[-4:]}"


class Keychain:
    """Discovers provider keys from environment variables and standardized folders."""

    def __init__(self, key_root: Path):
        self.key_root = key_root

    def discover(self) -> dict[str, list[ProviderKey]]:
        return {provider: self._provider_keys(provider) for provider in SUPPORTED_PROVIDERS}

    def available_providers(self) -> list[str]:
        discovered = self.discover()
        return [provider for provider, keys in discovered.items() if keys]

    def choose_provider(self, preferred: str | None = None) -> ProviderKey | None:
        discovered = self.discover()
        if preferred:
            preferred_keys = discovered.get(preferred, [])
            if preferred_keys:
                return preferred_keys[0]

        for provider in SUPPORTED_PROVIDERS:
            keys = discovered[provider]
            if keys:
                return keys[0]
        return None

    def _provider_keys(self, provider: str) -> list[ProviderKey]:
        keys: list[ProviderKey] = []
        env_name = ENV_KEY_NAMES[provider]
        env_value = os.getenv(env_name, "").strip()
        if env_value:
            keys.append(ProviderKey(provider=provider, value=env_value, source=f"env:{env_name}"))

        folder = self.key_root / provider
        primary = folder / "api_key.txt"
        if primary.exists():
            value = primary.read_text(encoding="utf-8").strip()
            if value:
                keys.append(ProviderKey(provider=provider, value=value, source=str(primary)))

        rotation_folder = folder / "keys"
        if rotation_folder.exists():
            for path in sorted(rotation_folder.glob("*.txt")):
                value = path.read_text(encoding="utf-8").strip()
                if value:
                    keys.append(ProviderKey(provider=provider, value=value, source=str(path)))

        return keys

