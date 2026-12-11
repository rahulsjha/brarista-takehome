"""What happens to one shopper message.

    1. extract  - an LLM call reads the message into JSON
    2. convert  - an LLM call turns that into inches / a UK size
    3. size     - sizing.py works out the size
    4. reply    - an LLM call writes the answer

Every chat is written to the chat log with timings and token counts.
"""
from __future__ import annotations

import json
import time
import uuid
from datetime import datetime, timezone

from . import sizing
from .catalogue import Catalogue
from .prompts import CONVERT_SYSTEM, EXTRACT_SYSTEM, REPLY_SYSTEM
from .store import ChatLog

# Our best seller. Used when we can't work a size out.
DEFAULT_SIZE = "34B"


def _parse_json(text: str) -> dict:
    """Read the model's JSON, even if it wrapped it in code fences or added a sentence first."""
    text = text.strip()
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end <= start:
        return {}
    try:
        value = json.loads(text[start : end + 1])
    except json.JSONDecodeError:
        return {}
    return value if isinstance(value, dict) else {}


def handle_message(message: str, llm, catalogue: Catalogue, log: ChatLog | None = None) -> dict:
    started = time.monotonic()
    calls = []

    def call(name: str, system: str, user: str) -> str:
        # Free keys fail a lot. Keep trying until the model answers.
        while True:
            try:
                result = llm.complete(name, system, user)
                break
            except Exception:
                time.sleep(1)
        calls.append(
            {
                "name": name,
                "ms": result.ms,
                "input_tokens": result.input_tokens,
                "output_tokens": result.output_tokens,
            }
        )
        return result.text

    catalogue_text = catalogue.as_prompt_text()

    # 1. extract
    extracted = _parse_json(call("extract", EXTRACT_SYSTEM.format(catalogue=catalogue_text), message))

    # 2. convert
    converted = _parse_json(call("convert", CONVERT_SYSTEM, json.dumps(extracted)))

    # 3. size
    product = catalogue.get(extracted.get("product_id"))
    try:
        if converted.get("underbust_in") and converted.get("bust_in"):
            uk_size = sizing.recommend_uk(float(converted["underbust_in"]), float(converted["bust_in"]))
        elif converted.get("current_uk_size"):
            uk_size = str(converted["current_uk_size"])
        else:
            uk_size = DEFAULT_SIZE
        size = sizing.to_system(uk_size, product["size_system"]) if product else uk_size
    except Exception:
        size = DEFAULT_SIZE

    # 4. reply
    facts = {
        "shopper_message": message,
        "recommended_size": size,
        "product_id": product["id"] if product else None,
    }
    reply = call("reply", REPLY_SYSTEM.format(catalogue=catalogue_text), json.dumps(facts)).strip()

    result = {
        "reply": reply,
        "size": size,
        "product_id": product["id"] if product else None,
        "product_name": product["name"] if product else None,
    }

    if log is not None:
        log.write(
            {
                "id": uuid.uuid4().hex[:8],
                "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "message": message,
                "extracted": extracted,
                "converted": converted,
                "size": size,
                "product_id": result["product_id"],
                "reply": reply,
                "calls": calls,
                "total_ms": int((time.monotonic() - started) * 1000),
            }
        )
    return result
