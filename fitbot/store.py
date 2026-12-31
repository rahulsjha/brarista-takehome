"""Appends one line per chat to data/chat_log.jsonl. On Vercel only /tmp can be written, and it is not kept."""
from __future__ import annotations

import json
import os
from pathlib import Path

from .config import DATA_DIR


class ChatLog:
    def __init__(self, path: Path | None = None):
        self.path = path or (Path("/tmp") if os.environ.get("VERCEL") else DATA_DIR) / "chat_log.jsonl"

    def write(self, entry: dict) -> None:
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(entry) + "\n")
