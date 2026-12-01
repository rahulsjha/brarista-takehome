"""Quick check that your API key and model work:  python -m fitbot.check"""
from __future__ import annotations

from .llm import LLMClient, LLMError


def main() -> int:
    client = LLMClient()
    s = client.settings
    print(f"Provider: {s.provider}   Model: {s.model}   RPM: {s.rpm}")
    try:
        result = client.complete("check", "You are a test.", "Reply with the single word: ready")
    except LLMError as exc:
        print(f"NOT WORKING: {exc}")
        return 1
    print(f"OK. Model replied: {result.text.strip()[:60]!r} in {result.ms} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
