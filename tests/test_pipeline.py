from fastapi.testclient import TestClient

from fitbot.app import create_app
from fitbot.llm import LLMError
from fitbot.pipeline import _parse_json, handle_message

from .conftest import FakeLLM


class NoLog:
    def write(self, entry):
        self.entry = entry


def test_one_model_call_and_a_size(catalogue):
    llm = FakeLLM({"extract": {"wants_size": True, "underbust": 34, "bust": 37, "underbust_unit": "in", "labelled": True}})
    result = handle_message("underbust 34in, bust 37in", llm, catalogue)
    assert result["size"] == "34C"
    assert llm.calls == ["extract"]


def test_unreadable_model_output_asks_instead_of_guessing(catalogue):
    result = handle_message("34 37", FakeLLM({"extract": "Sorry, I can't do that."}), catalogue)
    assert result["size"] is None
    assert "inches or cm" in result["reply"]


def test_earlier_messages_reach_the_model(catalogue):
    class Spy(FakeLLM):
        def complete(self, name, system, user):
            self.user = user
            return super().complete(name, system, user)

    llm = Spy({"extract": {"wants_size": True}})
    handle_message("snug please", llm, catalogue, history=["33in under, 37in bust, Aria"])
    assert "33in under" in llm.user and "snug please" in llm.user


def test_parse_json():
    assert _parse_json('{"bust": 36}') == {"bust": 36}
    assert _parse_json('```json\n{"bust": 36}\n```') == {"bust": 36}
    assert _parse_json('Sure! {"bust": 36} Hope that helps :}') == {"bust": 36}
    assert _parse_json('{"bust": 36} {"bust": 40}') == {"bust": 36}
    assert _parse_json('{"bust": 3') == {}
    assert _parse_json("no idea") == {}


def test_api_returns_null_size_for_a_question(catalogue):
    client = TestClient(create_app(FakeLLM({"extract": {"wants_size": False}}), catalogue, NoLog()))
    body = client.post("/api/chat", json={"message": "Do you deliver to Ireland?"}).json()
    assert body["size"] is None and body["reply"]


def test_api_still_replies_when_the_model_is_down(catalogue):
    class Broken:
        def complete(self, *args):
            raise LLMError("down")

    response = TestClient(create_app(Broken(), catalogue, NoLog())).post("/api/chat", json={"message": "hi"})
    assert response.status_code == 502
    assert response.json()["size"] is None and response.json()["reply"]
