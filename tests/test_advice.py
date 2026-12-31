"""Every branch of advice.py, given what the model would have read. No model involved."""
import pytest

from fitbot.advice import advise


def facts(product=None, under=None, bust=None, unit="in", **more):
    return {
        "wants_size": True, "underbust": under, "bust": bust, "underbust_unit": unit, "bust_unit": unit,
        "labelled": True, "product_ids": [product] if product else [], **more,
    }


NAMES = "Aria Wren Juniper Tamsin Fern Luna Stella Camille"


@pytest.mark.parametrize(
    "given, size, reason",
    [
        (facts("HZ-ARIA", 32, 37), "32DD", "size"),
        (facts("MV-CAMILLE", 34, 37), "90C", "size"),
        (facts("HZ-FERN", 78, 96, unit=None), "32E", "size"),  # can only be centimetres
        (facts("HZ-ARIA", 32, 36, unit=None, labelled=False), None, "unlabelled_numbers"),
        (facts("HZ-ARIA", 78, 96, unit="in"), None, "implausible"),
        (facts("HZ-ARIA", 36, 32), None, "bust_below_underbust"),
        (facts("HZ-ARIA", 32, 52), None, "off_the_chart"),
        (facts("HZ-ARIA", 34), None, "one_measurement"),
        (facts("HZ-ARIA"), None, "nothing_to_go_on"),
        (facts(None, 34, 37, other_product="Rosalind"), None, "unknown_product"),
        (facts("HZ-WREN", 34, 36), None, "sold_out"),
        (facts("HZ-ARIA", 28, 31), None, "not_made"),
        (facts("HZ-ARIA", wants_size=False), None, "not_a_size_question"),
        ({}, None, "unreadable"),
        # the size she wears now
        (facts("HZ-WREN", current_size="75E", current_size_system="EU"), "34DD", "size"),
        (facts("HZ-ARIA", current_size="75C"), None, "unclear_current_size"),
        (facts("HZ-ARIA", current_size="34C", current_size_fits=False), None, "current_size_does_not_fit"),
        (facts(None, current_size="34C"), None, "which_product"),
        # between bands
        (facts("HZ-WREN", 30.6, 34.5), "32C", "size"),  # runs small: up
        (facts("HZ-TAMSIN", 33.4, 38.5), "32E", "size"),  # runs large: down
        (facts("HZ-ARIA", 33, 37), None, "between"),  # true to size: ask
        (facts("HZ-ARIA", 33, 37, band_preference="snug"), "32DD", "size"),
        (facts("HZ-ARIA", 33, 37, band_preference="relaxed"), "34D", "size"),
        (facts("HZ-ARIA", 33, 37, current_size="34D"), "34D", "size"),
        (facts("HZ-WREN", 30.6, 34.5, band_preference="snug"), None, "between"),  # she and the bra disagree
        (facts("HZ-ARIA", 29, 33), "30D", "size"),  # we don't sell a 28 band
        (facts(None, 31, 35), None, "between"),
    ],
)
def test_advice(catalogue, given, size, reason):
    advice = advise(given, NAMES + " in German sizes", catalogue)
    assert (advice.size, advice.reason) == (size, reason)
    assert advice.reply


def test_a_country_she_never_mentioned_is_ignored(catalogue):
    given = facts("HZ-ARIA", current_size="75C", current_size_system="EU")
    assert advise(given, "I wear a 75C, size in the Aria?", catalogue).reason == "unclear_current_size"


def test_never_recommends_a_size_we_cannot_sell(catalogue):
    """Every product, across the whole range of bodies, with every preference."""
    for product in catalogue.products:
        for under in range(270, 400, 3):
            for diff in range(0, 120, 5):
                for pref in (None, "snug", "relaxed"):
                    given = facts(product["id"], under / 10, (under + diff) / 10, band_preference=pref)
                    size = advise(given, product["name"], catalogue).size
                    assert size is None or product["stock"][size] > 0


def test_the_between_question_names_both_sizes(catalogue):
    reply = advise(facts("HZ-ARIA", 33, 37), "Aria", catalogue).reply
    assert "32DD" in reply and "34D" in reply
