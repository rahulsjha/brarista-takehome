import pytest

from fitbot import sizing


def test_band_is_nearest_even_number():
    assert sizing.band_for_underbust(30.2) == 30
    assert sizing.band_for_underbust(31.8) == 32
    assert sizing.band_for_underbust(33.8) == 34
    assert sizing.band_for_underbust(36.0) == 36


@pytest.mark.parametrize("underbust, band", [(29, 30), (31, 32), (33, 34), (35, 36), (37, 38)])
def test_a_tie_between_bands_always_goes_up(underbust, band):
    assert sizing.band_for_underbust(underbust) == band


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


def test_every_cup_in_the_rule_book():
    cups = [sizing.cup_for_difference(d) for d in range(12)]
    assert cups == "AA A B C D DD E F FF G GG H".split()


def test_half_an_inch_rounds_up():
    assert sizing.cup_for_difference(2.5) == "C"
    assert sizing.cup_for_difference(4.5) == "DD"
    assert sizing.cup_for_difference(36.6 - 34.1) == "C"  # 2.4999999999999996 in floats


@pytest.mark.parametrize("diff", [-1, 11.5, 20])
def test_differences_off_the_table_are_not_clamped(diff):
    with pytest.raises(sizing.NoSuchSize):
        sizing.cup_for_difference(diff)


def test_recommend_from_measurements():
    assert sizing.recommend_uk(34, 37) == "34C"
    assert sizing.recommend_uk(30.4, 32.3) == "30B"


def test_centimetres():
    assert sizing.cm_to_in(2.54) == 1
    assert sizing.recommend_uk(sizing.cm_to_in(78), sizing.cm_to_in(88)) == "30D"  # T-503


@pytest.mark.parametrize(
    "uk, system, expected",
    [
        ("34C", "EU", "75C"),
        ("32B", "EU", "70B"),
        ("32DD", "EU", "70E"),
        ("34C", "FR", "90C"),  # T-504
        ("36D", "FR", "95D"),  # T-505
        ("34E", "US", "34DDD"),
        ("34DD", "UK", "34DD"),
    ],
)
def test_convert_both_ways(uk, system, expected):
    assert sizing.to_system(uk, system) == expected
    assert sizing.to_uk(expected, system) == uk


@pytest.mark.parametrize("size, system", [("34DDD", "UK"), ("75DD", "EU"), ("42C", "UK"), ("78J", "UK")])
def test_sizes_that_do_not_exist_are_refused(size, system):
    with pytest.raises(sizing.NoSuchSize):
        sizing.to_uk(size, system)


def test_parse_size():
    assert sizing.parse_size(" 36d ") == (36, "D")


def test_sister_sizes():
    assert sizing.sister_sizes("34C") == {"band_down": "32D", "band_up": "36B"}
    assert sizing.sister_sizes("32DD") == {"band_down": "30E", "band_up": "34D"}


@pytest.mark.parametrize("underbust, between", [(30.4, False), (30.5, True), (31, True), (31.5, True), (31.6, False)])
def test_between_bands(underbust, between):
    assert sizing.is_between_bands(underbust) is between


def test_between_bands_offers_two_sister_sizes():
    fit = sizing.fit_for(30.6, 34.5)
    assert (fit.smaller_band, fit.larger_band) == ("30D", "32C")
    fit = sizing.fit_for(33, 36)
    assert (fit.smaller_band, fit.larger_band) == ("32D", "34C")
