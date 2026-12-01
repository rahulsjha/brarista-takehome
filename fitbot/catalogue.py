"""The product catalogue (data/products.json)."""
from __future__ import annotations

import json
from pathlib import Path

from .config import DATA_DIR


class Catalogue:
    def __init__(self, path: Path | None = None):
        self.path = path or DATA_DIR / "products.json"
        self.products = json.loads(self.path.read_text(encoding="utf-8"))
        self._by_id = {p["id"]: p for p in self.products}

    def get(self, product_id: str | None) -> dict | None:
        if not product_id:
            return None
        return self._by_id.get(product_id)

    def as_prompt_text(self) -> str:
        """The whole catalogue as JSON, for the prompts."""
        return json.dumps(self.products, indent=2)
