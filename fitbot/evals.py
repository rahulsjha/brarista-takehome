"""Is Fitbot's advice right?

    python -m fitbot.evals          the real model reads every message in evals/golden.jsonl (about 8 min at 10 RPM)
    python -m fitbot.evals --edge   the same for evals/edge_cases.jsonl: odd wording, tricks and whole conversations
    python -m fitbot.evals --replay no key, a second: re-checks the rules on what the model read last time

--edge and --replay work together. Use the real model after changing a prompt or the model, --replay after
changing anything else.
A case passes if the size is one of its `accept` values (null = asked or declined). A wrong size
costs 5 points, a question we didn't need costs nothing but earns nothing.
Exit code: 0 pass, 1 the advice is not good enough, 2 it could not run.
"""
from __future__ import annotations

import argparse
import json
import statistics
import sys
import time

from .catalogue import Catalogue
from .config import ROOT
from .llm import LLMClient, LLMError, LLMResult
from .pipeline import handle_message

GOLDEN = ROOT / "evals" / "golden.jsonl"
EDGE_CASES = ROOT / "evals" / "edge_cases.jsonl"
LAST_READ = ROOT / "evals" / "last_read.json"
MIN_RIGHT = 0.9
WRONG_COST = 5


class Recorder:
    """Passes calls through to the real model and keeps the answers."""

    def __init__(self, llm):
        self.llm, self.results = llm, []

    def complete(self, name, system, user) -> LLMResult:
        self.results.append(self.llm.complete(name, system, user))
        return self.results[-1]


class Replay:
    def __init__(self, text: str):
        self.text = text

    def complete(self, name, system, user) -> LLMResult:
        return LLMResult(self.text, 0, 0, 0)


def grade(size: str | None, accept: list) -> str:
    if size in accept:
        return "PASS"
    return "ASKED" if size is None else "WRONG"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check Fitbot's advice against known right answers.")
    parser.add_argument("--replay", action="store_true", help="use what the model read last time, no key needed")
    parser.add_argument("--only", default="", help="comma-separated case ids; does not update the saved run")
    parser.add_argument("--show", action="store_true", help="print every reply")
    parser.add_argument("--edge", action="store_true", help="run the edge cases instead of the main set")
    args = parser.parse_args(argv)

    cases = [json.loads(line) for line in (EDGE_CASES if args.edge else GOLDEN).read_text(encoding="utf-8").splitlines() if line]
    if args.only:
        cases = [c for c in cases if c["id"] in args.only.split(",")]
    catalogue = Catalogue()
    recorder = Recorder(LLMClient())
    saved = json.loads(LAST_READ.read_text(encoding="utf-8")) if LAST_READ.exists() else {}
    missing = [c["id"] for c in cases if c["id"] not in saved]
    if not cases or (args.replay and missing):
        print(f"Nothing saved for {', '.join(missing) or 'any case'}. Run without --replay first.")
        return 2

    tally = {"PASS": 0, "ASKED": 0, "WRONG": 0}
    read, waits = {}, []
    for case in cases:
        started = time.monotonic()
        *earlier, message = case.get("messages") or [case["message"]]  # a conversation is judged on its last answer
        try:
            result = handle_message(message, Replay(saved[case["id"]]) if args.replay else recorder, catalogue, history=earlier)
        except LLMError as exc:
            print(f"Could not run: {exc}")
            return 2
        waits.append(time.monotonic() - started)
        if not args.replay:
            read[case["id"]] = recorder.results[-1].text
        verdict = grade(result["size"], case["accept"])
        tally[verdict] += 1
        if verdict != "PASS" or args.show:
            wanted = " or ".join(a or "no size" for a in case["accept"])
            print(f"{verdict:5} {case['id']}  got {result['size'] or 'no size'}, wanted {wanted}  ({case['why']})\n      she said: {' / '.join([*earlier, message])}\n      Fitbot:   {result['reply']}")

    right = tally["PASS"] / len(cases)
    print(f"\n{tally['PASS']}/{len(cases)} right ({right:.0%}), {tally['WRONG']} wrong sizes, {tally['ASKED']} needless questions.  Score {tally['PASS'] - WRONG_COST * tally['WRONG']}/{len(cases)}")
    if not args.replay:
        r = recorder.results
        print(
            f"Per chat: {len(r) / len(cases):.0f} model call, {statistics.mean(x.input_tokens for x in r):.0f} tokens in, "
            f"{statistics.mean(x.output_tokens for x in r):.0f} out, model time {statistics.median(x.ms for x in r) / 1000:.1f}s median"
        )
        if not args.only:
            LAST_READ.write_text(json.dumps({**saved, **read}, indent=1, ensure_ascii=False), encoding="utf-8")
    ok = tally["WRONG"] == 0 and right >= MIN_RIGHT
    print("PASS" if ok else f"FAIL: needs 0 wrong sizes and {MIN_RIGHT:.0%} right")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
