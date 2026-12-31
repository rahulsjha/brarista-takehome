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


@pytest.mark.parametrize(
    "message, size",
    [
        ("underbust 32-33 inches, bust 37, Aria", None),
        ("underbust 32 to 33 in, bust 37 in, Aria", None),
        ("underbust 32in, bust 36.5 or 37in, Aria", None),
        ("32-37 inches, Aria", "32DD"),  # under and bust, not a range
        ("underbust -32in, bust -37in, Aria", "32DD"),  # dashes, not minus signs
    ],
)
def test_a_range_is_not_one_number(catalogue, message, size):
    assert advise(facts("HZ-ARIA", 32, 37), message, catalogue).size == size


def test_a_greeting_gets_a_greeting(catalogue):
    assert advise(facts(wants_size=False), "hi", catalogue).reply.startswith("Hello")
    assert "customer service" in advise(facts(wants_size=False), "Do you deliver to Ireland?", catalogue).reply


def test_naming_another_bra_moves_the_chat_on(catalogue):
    given = {**facts("HZ-WREN", 34, 37), "product_ids": ["HZ-WREN", "MV-CAMILLE"]}
    said = "34in under, 37in bust, Wren. what about the Camille?"
    assert advise(given, said, catalogue, latest="what about the Camille?").size == "90C"
    assert advise(given, said, catalogue).reason == "several_products"


def test_one_number_after_a_range_is_accepted(catalogue):
    said = "underbust 32-33in, bust 37in, Aria. it's 32"
    assert advise(facts("HZ-ARIA", 32, 37), said, catalogue, latest="it's 32").size == "32DD"


@pytest.mark.parametrize(
    "message, size",
    [
        ("Stella T-Shirt? underbust 76, bust 89. thx", "65E"),
        ("Stella T-Shirt, 76 and 89", None),
        ("Stella T-Shirt, is 76 and 89 my underbust and bust?", None),
    ],
)
def test_her_own_label_beats_the_models_doubt(catalogue, message, size):
    stella = next(p["id"] for p in catalogue.products if p["name"] == "Stella T-Shirt")
    given = {**facts(stella, 76, 89), "labelled": False, "underbust_unit": None, "bust_unit": None}
    assert advise(given, message, catalogue).size == size


@pytest.mark.parametrize(
    "message, size",
    [
        ("76cm underbust, 89cm bust, the margo plunge", "80E"),
        ("76cm underbust, 89cm bust, the french plunge", None),
        ("76cm underbust, 89cm bust", "30DD"),
    ],
)
def test_a_garbled_name_never_gets_a_bare_uk_size(catalogue, message, size):
    margaux = next(p["id"] for p in catalogue.products if p["name"].startswith("Margaux"))
    assert advise(facts(margaux, 76, 89, "cm"), message, catalogue).size == size


@pytest.mark.parametrize(
    "message, size",
    [
        ("32/33 under, 37 bust Aria", None),
        ("32in-33in under, 37 bust, Aria", None),
        ("between 32 and 33 under, 37 bust, Aria", None),
        ("32-33 under, 37 bust, Aria\nIs there 1 in black? What size do I need?", None),
        ("32-33 under, 37 bust, Aria\nit's 32\nsnug please", "32DD"),
        ("32/37 Aria", "32DD"),
    ],
)
def test_ranges_in_any_shape(catalogue, message, size):
    assert advise(facts("HZ-ARIA", 32, 37), message, catalogue, latest=message.split("\n")[-1]).size == size


def test_a_close_pair_is_not_a_range(catalogue):
    assert advise(facts("HZ-ARIA", 32, 34), "32/34 Aria", catalogue).size == "32B"


def test_a_wide_range_in_cm(catalogue):
    assert advise(facts("HZ-ARIA", 80, 94, "cm"), "80 to 85 cm under, 94 bust, Aria", catalogue).reason == "a_range"


@pytest.mark.parametrize(
    "message, size",
    [
        ("I am a 34G, can you tell us my size in the Tamsin?", None),  # the model claims US, she didn't: ask
        ("I wear a 34G in the States, Tamsin?", "34F"),
        ("34G at Victoria's Secret, Tamsin?", "34F"),
        ("I'm from new york, 34G, Tamsin?", None),
        ("I'm a us 34G, Tamsin?", "34F"),
        ("34G in us sizes, Tamsin?", "34F"),
        ("34G (US), Tamsin?", "34F"),
        ("34g us, Tamsin?", "34F"),
    ],
)
def test_us_the_word_is_not_us_the_country(catalogue, message, size):
    given = facts("HZ-TAMSIN", current_size="34G", current_size_system="US", current_size_fits=True)
    assert advise(given, message, catalogue).size == size


@pytest.mark.parametrize("under, bust, missing", [(27, 32, "26"), (41, 45, "42")])
def test_it_never_names_a_band_that_does_not_exist(catalogue, under, bust, missing):
    advice = advise(facts(None, under, bust), "what size am I?", catalogue)
    assert advice.size is None and missing not in advice.reply


def test_small_replies_that_were_wrong(catalogue):
    ines = next(p for p in catalogue.products if p["name"].startswith("In"))
    assert not catalogue.mentioned(ines, "34 inches and 37 inches")
    said = "Earlier messages:\n32 under\n\nLatest message:\nhi"
    assert advise(facts(wants_size=False), said, catalogue, latest="hi").reply.startswith("Hello")
    mixed = {**facts("HZ-ARIA", 32, 94), "underbust_unit": None, "bust_unit": None}
    assert "94 centimetres" in advise(mixed, "32 under 94 bust Aria", catalogue).reply


def test_a_plain_uk_size_needs_no_country(catalogue):
    plain = facts("HZ-TAMSIN", current_size="34G", current_size_system=None)
    same_everywhere = facts("HZ-TAMSIN", current_size="34D", current_size_system="US")
    assert advise(plain, "I'm a 34G, Tamsin?", catalogue).size == "34G"
    assert advise(same_everywhere, "I'm a 34D, Tamsin?", catalogue).reason != "unclear_current_size"


def test_it_does_not_ask_twice_how_she_likes_her_band(catalogue):
    advice = advise(facts("HZ-WREN", 31, 35, band_preference="snug"), "31in under, 35in bust, Wren. snug", catalogue)
    assert advice.size is None and "?" not in advice.reply
    assert "32D is the usual choice" in advice.reply and "30DD" in advice.reply


# -- found by review: each of these used to get a confident, possibly wrong size --
@pytest.mark.parametrize("given, message", [
    (facts("HZ-ARIA", current_size="34C"), "I'm a 34C or 34D depending on the brand, Aria?"),
    (facts("HZ-ARIA", current_size="34C"), "I wear 34C/D, Aria?"),
    (facts("HZ-ARIA", 38, None, current_size="32D"), "my underbust is 38 inches and I wear a 32D, Aria?"),
    (facts("HZ-ARIA", 80, 95, unit="cm"), "underbust 70-80cm, bust 95cm, Aria"),
    (facts("HZ-ARIA", 32, 37), "underbust 32 to 36 inches, bust 37 inches, Aria"),
    (facts("HZ-TAMSIN", current_size="34G", current_size_system="AU"), "Australian 34G, Tamsin?"),
])
def test_it_asks_when_she_gave_two_answers(catalogue, given, message):
    assert advise(given, message, catalogue).size is None


def test_the_brand_she_wants_is_not_the_country_she_wears(catalogue):
    camille = next(p for p in catalogue.products if p["name"].startswith("Camille"))
    given = facts(camille["id"], current_size="85C", current_size_system="FR")
    assert advise(given, "I wear an 85C. What size in the Maison Verre Camille?", catalogue).size is None


def test_choosing_one_of_two_sizes_is_an_answer(catalogue):
    said = "I'm a 34C or 34D, Aria?\nthe 34C fits best"
    assert advise(facts("HZ-ARIA", current_size="34C"), said, catalogue).reason != "two_current_sizes"


def test_us_in_small_letters_from_the_model(catalogue):
    given = facts("HZ-TAMSIN", current_size="34G", current_size_system="us")
    assert advise(given, "I'm a US 34G, Tamsin?", catalogue).size == "34F"
