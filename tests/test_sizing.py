from fitbot import sizing


def test_band_is_nearest_even_number():
    assert sizing.band_for_underbust(30.2) == 30
    assert sizing.band_for_underbust(33.8) == 34
    assert sizing.band_for_underbust(36.0) == 36


def test_single_letter_cups():
    assert sizing.cup_for_difference(1) == "A"
    assert sizing.cup_for_difference(2) == "B"
    assert sizing.cup_for_difference(3) == "C"
    assert sizing.cup_for_difference(4) == "D"


def test_double_letter_cups():
    # Added by Dana after a customer complaint. See docs/sizing-notes.md.
    assert sizing.cup_for_difference(5) == "DD"
    assert sizing.cup_for_difference(6) == "E"
    assert sizing.cup_for_difference(8) == "FF"


def test_recommend_from_measurements():
    assert sizing.recommend_uk(34, 37) == "34C"
    assert sizing.recommend_uk(30.4, 32.3) == "30B"


def test_convert_to_eu():
    assert sizing.to_system("34C", "EU") == "75C"
    assert sizing.to_system("32B", "EU") == "70B"


def test_parse_size():
    assert sizing.parse_size(" 36d ") == (36, "D")
