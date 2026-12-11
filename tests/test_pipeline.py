from fitbot.pipeline import _parse_json, handle_message

from .conftest import FakeLLM


def test_measurements_give_a_size(catalogue):
    llm = FakeLLM(
        {
            "extract": {"underbust": 34, "bust": 37, "unit": "in", "current_size": None, "product_id": None, "confidence": 0.9},
            "convert": {"underbust_in": 34, "bust_in": 37, "current_uk_size": None},
            "reply": "You're a 34C!",
        }
    )
    result = handle_message("underbust 34in, bust 37in", llm, catalogue)
    assert result["size"] == "34C"
    assert llm.calls == ["extract", "convert", "reply"]


def test_falls_back_to_best_seller(catalogue):
    llm = FakeLLM(
        {
            "extract": {"underbust": None, "bust": None, "unit": None, "current_size": None, "product_id": None, "confidence": 0.2},
            "convert": {"underbust_in": None, "bust_in": None, "current_uk_size": None},
            "reply": "Our most popular size is 34B.",
        }
    )
    result = handle_message("do you deliver to Ireland?", llm, catalogue)
    assert result["size"] == "34B"


def test_parse_json_inside_code_fences():
    assert _parse_json('```json\n{"bust": 36}\n```') == {"bust": 36}


def test_parse_json_after_a_sentence():
    assert _parse_json('Sure! Here is the JSON: {"bust": 36}') == {"bust": 36}
