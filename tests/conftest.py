"""Test helpers. Tests never call a real model: they use FakeLLM."""
from __future__ import annotations

import json

import pytest

from fitbot.catalogue import Catalogue
from fitbot.llm import LLMResult


class FakeLLM:
    """Stands in for LLMClient. Give it the text each named call should return."""

    def __init__(self, answers: dict):
        self.answers = answers
        self.calls = []

    def complete(self, name: str, system: str, user: str) -> LLMResult:
        self.calls.append(name)
        answer = self.answers[name]
        if not isinstance(answer, str):
            answer = json.dumps(answer)
        return LLMResult(text=answer, input_tokens=0, output_tokens=0, ms=0)


@pytest.fixture
def catalogue() -> Catalogue:
    return Catalogue()
