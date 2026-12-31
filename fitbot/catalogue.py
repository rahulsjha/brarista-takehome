"""The product catalogue (data/products.json)."""
from __future__ import annotations

import difflib
import json
import re
import unicodedata
from pathlib import Path

from .config import DATA_DIR
from .sizing import NoSuchSize, to_uk


def _words(text: str) -> list[str]:
    """Lower-case words without accents: 'Élodie' -> 'elodie'."""
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.findall(r"[a-z]+", plain)


class Catalogue:
    def __init__(self, path: Path | None = None):
        self.path = path or DATA_DIR / "products.json"
        self.products = json.loads(self.path.read_text(encoding="utf-8"))
        self._by_id = {p["id"]: p for p in self.products}
        self._check_size_systems()

    def _check_size_systems(self) -> None:
        """Refuse to start if a product's sizes don't belong to its size system.

        Maison Verre was labelled EU but stocked in French sizes, so every shopper was sent a band
        three sizes too small. A wrong label must fail here, not at the shopper.
        """
        for product in self.products:
            for size in product["stock"]:
                try:
                    to_uk(size, product["size_system"])
                except NoSuchSize as exc:
                    raise ValueError(f"{product['id']}: {exc}. Is its size_system right?") from exc

    def get(self, product_id: str | None) -> dict | None:
        if not product_id:
            return None
        return self._by_id.get(product_id)

    def as_prompt_text(self) -> str:
        """One short line per product. Stock, prices and descriptions stay out of the prompt."""
        return "\n".join(f"{p['id']}: {p['brand']} {p['name']}" for p in self.products)

    @staticmethod
    def mentioned(product: dict, message: str) -> bool:
        """Did she really name this product (typos allowed) or its brand? Guards against a model guess."""
        said = [word for word in _words(message) if word not in ("inch", "inches")]  # not a misspelt Inès
        first_name = _words(product["name"])[0]
        brand = _words(product["brand"])
        if any(word[:4] == first_name[:4] for word in said):  # "margo" is Margaux
            return True
        # Any looser than 0.7 and "under" becomes Juniper.
        return bool(difflib.get_close_matches(first_name, said, n=1, cutoff=0.7)) or brand[0] in said
