"""What happens to one shopper message.

    1. read    - one LLM call turns the message into facts (prompts.py)
    2. advise  - advice.py applies the fit team's rules and our stock, and writes the reply

Every chat is written to the chat log with timings and token counts.
"""
from __future__ import annotations

import json
import time
import uuid
from datetime import datetime, timezone

from .advice import advise
from .catalogue import Catalogue
from .prompts import EXTRACT_SYSTEM
from .store import ChatLog

MAX_HISTORY = 6
MAX_LENGTH = 2000  # characters of one message; nobody needs more to describe a bra


def _parse_json(text: str) -> dict:
    """The first JSON object in the text, ignoring code fences or chatter around it."""
    start = text.find("{")
    if start == -1:
        return {}
    try:
        value, _ = json.JSONDecoder().raw_decode(text[start:])
    except (ValueError, RecursionError):  # broken JSON, an absurdly long number, endless nesting
        return {}
    return value


def _clean(facts: dict) -> dict:
    """Drop anything of the wrong type, so advice.py only ever sees text, numbers, true/false or a list of ids."""
    ids = facts.get("product_ids")
    ids = [ids] if isinstance(ids, str) else ids if isinstance(ids, list) else []
    plain = {key: value for key, value in facts.items() if isinstance(value, (str, int, float, bool))}
    if plain or ids:
        plain["product_ids"] = list(dict.fromkeys(i for i in ids if isinstance(i, str)))
    return plain


def handle_message(
    message: str, llm, catalogue: Catalogue, log: ChatLog | None = None, history: list[str] | None = None
) -> dict:
    """`history` is what she said earlier in this chat, oldest first."""
    started = time.monotonic()
    message = message[:MAX_LENGTH]
    earlier = [text[:MAX_LENGTH] for text in (history or [])[-MAX_HISTORY:]]
    said = message
    if earlier:
        said = "Earlier messages:\n" + "\n".join(earlier) + "\n\nLatest message:\n" + message

    read = llm.complete("extract", EXTRACT_SYSTEM.format(catalogue=catalogue.as_prompt_text()), said)
    facts = _clean(_parse_json(read.text))
    advice = advise(facts, said, catalogue, latest=message)

    product = advice.product
    result = {
        "reply": advice.reply,
        "size": advice.size,
        "product_id": product["id"] if product else None,
        "product_name": product["name"] if product else None,
    }

    if log is not None:
        log.write(
            {
                "id": uuid.uuid4().hex[:8],
                "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "message": message,
                "history": earlier,
                "extracted": facts,
                "reason": advice.reason,
                "size": advice.size,
                "product_id": result["product_id"],
                "reply": advice.reply,
                "calls": [
                    {"name": "extract", "ms": read.ms, "input_tokens": read.input_tokens, "output_tokens": read.output_tokens}
                ],
                "total_ms": int((time.monotonic() - started) * 1000),
            }
        )
    return result
