"""One small client for three providers: Gemini, OpenAI and Anthropic.

Every call goes through LLMClient.complete(name, system, user).
`name` is only a label for the log ("extract").
"""
from __future__ import annotations

import threading
import time
from dataclasses import dataclass

import httpx

from .config import Settings, get_settings


MAX_OUTPUT_TOKENS = 1024


class LLMError(Exception):
    """The provider refused the call or returned something we can't use."""


@dataclass
class LLMResult:
    text: str
    input_tokens: int
    output_tokens: int
    ms: int


class LLMClient:
    def __init__(self, settings: Settings | None = None, timeout: float = 20.0):
        self.settings = settings or get_settings()
        self.timeout = timeout
        self._http = httpx.Client(timeout=timeout)  # reused, so later calls skip the TLS handshake
        self._lock = threading.Lock()
        self._last_call = 0.0

    # -- pacing -----------------------------------------------------------
    def _wait_for_slot(self) -> None:
        """Space calls out so we stay under LLM_RPM."""
        gap = 60.0 / max(self.settings.rpm, 1)
        with self._lock:
            wait = self._last_call + gap - time.monotonic()
            if wait > 0:
                time.sleep(wait)
            self._last_call = time.monotonic()

    # -- public -----------------------------------------------------------
    def complete(self, name: str, system: str, user: str) -> LLMResult:
        s = self.settings
        if not s.api_key:
            raise LLMError("LLM_API_KEY is empty. Copy .env.example to .env and add your key.")
        if not s.model:
            raise LLMError("LLM_MODEL is empty. Set a model ID in .env.")

        last_error = "unknown error"
        for attempt in range(4):
            self._wait_for_slot()
            started = time.monotonic()
            try:
                response = self._send(system, user)
            except httpx.HTTPError as exc:
                last_error = f"network error: {exc}"
                time.sleep(2 * (attempt + 1))
                continue
            ms = int((time.monotonic() - started) * 1000)

            if response.status_code == 429 or response.status_code >= 500:
                last_error = f"{response.status_code}: {response.text[:300]}"
                retry_after = response.headers.get("retry-after")
                try:
                    delay = float(retry_after) if retry_after else 5.0 * (attempt + 1)
                except ValueError:
                    delay = 5.0 * (attempt + 1)
                time.sleep(min(delay, 60.0))
                continue
            if response.status_code >= 400:
                raise LLMError(f"{s.provider} said {response.status_code}: {response.text[:500]}")

            try:
                data = response.json()
            except ValueError as exc:
                raise LLMError(f"{s.provider} sent something that isn't JSON") from exc
            text, tokens_in, tokens_out = self._read(data)
            return LLMResult(text=text, input_tokens=tokens_in, output_tokens=tokens_out, ms=ms)

        raise LLMError(f"{s.provider} kept failing after 4 tries ({last_error})")

    # -- providers --------------------------------------------------------
    def _send(self, system: str, user: str) -> httpx.Response:
        s = self.settings
        if s.provider == "gemini":
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{s.model}:generateContent"
            headers = {"x-goog-api-key": s.api_key}
            body = {
                "system_instruction": {"parts": [{"text": system}]},
                "contents": [{"role": "user", "parts": [{"text": user}]}],
                "generationConfig": {"temperature": 0, "maxOutputTokens": MAX_OUTPUT_TOKENS},
            }
        elif s.provider == "openai":
            url = "https://api.openai.com/v1/chat/completions"
            headers = {"Authorization": f"Bearer {s.api_key}"}
            body = {
                "model": s.model,
                "max_completion_tokens": MAX_OUTPUT_TOKENS,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user", "content": user},
                ],
            }
        elif s.provider == "anthropic":
            url = "https://api.anthropic.com/v1/messages"
            headers = {"x-api-key": s.api_key, "anthropic-version": "2023-06-01"}
            body = {
                "model": s.model,
                "max_tokens": MAX_OUTPUT_TOKENS,
                "system": system,
                "messages": [{"role": "user", "content": user}],
            }
        else:
            raise LLMError(f"Unknown LLM_PROVIDER '{s.provider}'. Use gemini, openai or anthropic.")
        return self._http.post(url, headers=headers, json=body)

    def _read(self, data: dict) -> tuple[str, int, int]:
        s = self.settings
        try:
            if s.provider == "gemini":
                parts = data["candidates"][0]["content"]["parts"]
                text = "".join(p.get("text", "") for p in parts)
                usage = data.get("usageMetadata", {})
                return text, usage.get("promptTokenCount", 0), usage.get("candidatesTokenCount", 0)
            if s.provider == "openai":
                text = data["choices"][0]["message"]["content"] or ""
                usage = data.get("usage", {})
                return text, usage.get("prompt_tokens", 0), usage.get("completion_tokens", 0)
            text = "".join(b.get("text", "") for b in data["content"] if b.get("type") == "text")
            usage = data.get("usage", {})
            return text, usage.get("input_tokens", 0), usage.get("output_tokens", 0)
        except (KeyError, IndexError, TypeError) as exc:
            raise LLMError(f"Unexpected reply shape from {s.provider}: {str(data)[:300]}") from exc
