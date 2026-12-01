"""Settings, read from .env (or the environment)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
WEB_DIR = ROOT / "web"


def _load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass
class Settings:
    provider: str
    api_key: str
    model: str
    rpm: int


def get_settings() -> Settings:
    _load_dotenv(ROOT / ".env")
    return Settings(
        provider=os.environ.get("LLM_PROVIDER", "gemini").lower(),
        api_key=os.environ.get("LLM_API_KEY", ""),
        model=os.environ.get("LLM_MODEL", ""),
        rpm=int(os.environ.get("LLM_RPM", "5") or 5),
    )
