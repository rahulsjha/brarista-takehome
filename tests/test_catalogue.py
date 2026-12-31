import json

import pytest

from fitbot.catalogue import Catalogue


def test_french_products_are_sold_in_french_sizes(catalogue):
    systems = {p["size_system"] for p in catalogue.products if p["brand"] == "Maison Verre"}
    assert systems == {"FR"}


def test_a_product_with_the_wrong_size_system_is_refused(tmp_path, catalogue):
    product = dict(catalogue.get("MV-CAMILLE"), size_system="EU")
    path = tmp_path / "products.json"
    path.write_text(json.dumps([product]))
    with pytest.raises(ValueError, match="MV-CAMILLE"):
        Catalogue(path)


@pytest.mark.parametrize(
    "product_id, message, expected",
    [
        ("HZ-ARIA", "size in the arya please", True),
        ("MV-ELODIE", "Elodie full cup?", True),
        ("MV-MARGAUX", "the maison verre plunge", True),
        ("LU-LUNA", "do you have a plunge", False),
    ],
)
def test_only_products_she_named_count(catalogue, product_id, message, expected):
    assert catalogue.mentioned(catalogue.get(product_id), message) is expected
