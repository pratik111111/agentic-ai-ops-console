from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from typing import Protocol

from job_ready_ai.core.config import Settings
from job_ready_ai.core.keychain import Keychain, ProviderKey


@dataclass(frozen=True)
class LLMRequest:
    system_prompt: str
    user_prompt: str
    temperature: float = 0.2


@dataclass(frozen=True)
class LLMResponse:
    provider: str
    model: str
    content: str
    live: bool


class LLMProvider(Protocol):
    provider_name: str

    def complete(self, request: LLMRequest) -> LLMResponse:
        ...


class LocalSimulationProvider:
    provider_name = "local-simulation"

    def complete(self, request: LLMRequest) -> LLMResponse:
        content = (
            "Simulation response:\n"
            f"- Role focus: {request.system_prompt[:220]}\n"
            f"- Task signal: {request.user_prompt[:520]}\n"
            "- Recommendation: produce a specific, auditable next step with clear acceptance criteria."
        )
        return LLMResponse(
            provider=self.provider_name,
            model="deterministic-local",
            content=content,
            live=False,
        )


class HTTPProvider:
    def __init__(self, key: ProviderKey, model: str):
        self.key = key
        self.model = model
        self.provider_name = key.provider

    def complete(self, request: LLMRequest) -> LLMResponse:
        if self.provider_name in {"openai", "groq"}:
            content = self._openai_compatible(request)
        elif self.provider_name == "anthropic":
            content = self._anthropic(request)
        elif self.provider_name == "gemini":
            content = self._gemini(request)
        else:
            raise ValueError(f"Unsupported provider: {self.provider_name}")

        return LLMResponse(
            provider=self.provider_name,
            model=self.model,
            content=content,
            live=True,
        )

    def _post_json(self, url: str, payload: dict, headers: dict[str, str]) -> dict:
        data = json.dumps(payload).encode("utf-8")
        headers = {
            "Accept": "application/json",
            "User-Agent": "job-ready-ai/0.1.0 Python urllib client",
            **headers,
        }
        request = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(request, timeout=45) as response:
                return json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(f"{self.provider_name} API error {exc.code}: {body}") from exc

    def _openai_compatible(self, request: LLMRequest) -> str:
        base_url = {
            "openai": "https://api.openai.com/v1/chat/completions",
            "groq": "https://api.groq.com/openai/v1/chat/completions",
        }[self.provider_name]
        payload = {
            "model": self.model,
            "temperature": request.temperature,
            "messages": [
                {"role": "system", "content": request.system_prompt},
                {"role": "user", "content": request.user_prompt},
            ],
        }
        data = self._post_json(
            base_url,
            payload,
            {
                "Authorization": f"Bearer {self.key.value}",
                "Content-Type": "application/json",
            },
        )
        return data["choices"][0]["message"]["content"]

    def _anthropic(self, request: LLMRequest) -> str:
        payload = {
            "model": self.model,
            "temperature": request.temperature,
            "max_tokens": 1200,
            "system": request.system_prompt,
            "messages": [{"role": "user", "content": request.user_prompt}],
        }
        data = self._post_json(
            "https://api.anthropic.com/v1/messages",
            payload,
            {
                "x-api-key": self.key.value,
                "anthropic-version": "2023-06-01",
                "Content-Type": "application/json",
            },
        )
        return "".join(block.get("text", "") for block in data.get("content", []))

    def _gemini(self, request: LLMRequest) -> str:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"{self.model}:generateContent?key={self.key.value}"
        )
        payload = {
            "systemInstruction": {"parts": [{"text": request.system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": request.user_prompt}]}],
            "generationConfig": {"temperature": request.temperature},
        }
        data = self._post_json(url, payload, {"Content-Type": "application/json"})
        return data["candidates"][0]["content"]["parts"][0]["text"]


def build_provider(settings: Settings) -> LLMProvider:
    selected_key = Keychain(settings.key_root).choose_provider(settings.ai_provider)
    if not selected_key or not settings.allow_live_provider_calls:
        return LocalSimulationProvider()
    return HTTPProvider(selected_key, settings.models[selected_key.provider])
