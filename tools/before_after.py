"""Write BEFORE_AFTER.md: every November chat, with the reply the shopper got then and the reply she gets now.

    python -m tools.before_after        no key needed

Before is the shop's own log (data/chat_log_november.jsonl). After is today's code, given what the real
model read from the same message (evals/last_read.json).
"""
import json

from fitbot.catalogue import Catalogue
from fitbot.config import ROOT
from fitbot.evals import GOLDEN, LAST_READ, Replay, grade
from fitbot.pipeline import handle_message

INTRO = """# Before and after: what shoppers were told

The {n} chats below are the shop's real November log.

- **Before:** the exact reply in the log.
- **After:** the reply from the finished code to the same message, using the real model's reading of it.

To rebuild this page: `python -m tools.before_after` (no key needed). For screenshots, see [traces/README.md](traces/README.md). For how a message becomes a reply, see the [diagrams](docs/architecture/README.md).

## 1. Summary

| Result | Before | After |
|---|---|---|
| Right | {b[PASS]} of {n} | **{a[PASS]} of {n}** |
| Wrong size, or a size when it should have asked or said no | {b[WRONG]} | **{a[WRONG]}** |
| Question when it could have answered | {b[ASKED]} | **{a[ASKED]}** |

"Right" is judged against answers worked out from `docs/sizing-notes.md` and the stock list. Some chats accept more than one answer, such as a size or a question.

In the "Working" column, "diff" is bust minus underbust in inches, and T-numbers are complaints in `data/complaints.md`.

| # | Group | Chats |
|---|---|---|
| 2 | [Told the wrong size](#2-told-the-wrong-size) | {wrong} |
| 3 | [Given a size when no size was right](#3-given-a-size-when-no-size-was-right) | {guess} |
| 4 | [Already right](#4-already-right) | {right} |
| 5 | [Harder cases found later](#5-harder-cases-found-later) | see table |
"""

EDGE = """
## 5. Harder cases found later

We then wrote 80 more difficult messages (`evals/edge_cases.jsonl`). Here, "before" is our own code before the last fixes, not the inherited bot.

| She says | Before | After | Cause |
|---|---|---|---|
| "76cm underbust, 89cm bust … the margo plunge" | 30DD, a UK size | **80E** | The typo hid the bra's name, and that bra is sold in French sizes |
| "underbust 32-33 inches, bust 37 inches, Aria" | 32DD | **Asks for one number** | At 33 she would be between two bands |
| "32in under, 35in bust, Wren", then "what about the Camille?" | Asked which bra | **Answers for the Camille** | A new bra name now moves the chat on |
| "underbust 76, bust 89", Stella T-Shirt | Asked which was which | **65E** | She had already said which was which |
| "hi" | "I can't help with that one" | **Says hello and asks for measurements** | A greeting was treated as an off-topic question |

| All 80 | Right | Wrong size | Needless question |
|---|---|---|---|
| Before the fixes, real model | 77 | 1 | 2 |
| After, same model answers | **79** | **0** | 1 |
"""


def cell(size, reply):
    reply = " ".join(reply.split()).replace("|", "\\|")
    return f"**{size or 'No size'}**<br>{reply}"


def main():
    catalogue = Catalogue()
    cases = {c["id"]: c for c in map(json.loads, GOLDEN.read_text(encoding="utf-8").splitlines())}
    read = json.loads(LAST_READ.read_text(encoding="utf-8"))
    log = (ROOT / "data" / "chat_log_november.jsonl").read_text(encoding="utf-8").splitlines()
    before, after = dict.fromkeys(("PASS", "WRONG", "ASKED"), 0), dict.fromkeys(("PASS", "WRONG", "ASKED"), 0)
    groups = {"wrong": [], "guess": [], "right": []}
    for chat in map(json.loads, log):
        case = cases[chat["id"]]
        now = handle_message(chat["message"], Replay(read[chat["id"]]), catalogue)
        verdict = grade(chat["size"], case["accept"])
        before[verdict] += 1
        after[grade(now["size"], case["accept"])] += 1
        group = "right" if verdict == "PASS" else "wrong" if any(case["accept"]) else "guess"
        message = chat["message"].replace("|", "\\|")
        groups[group].append(f"| {chat['id']} | {message} | {cell(chat['size'], chat['reply'])} | {cell(now['size'], now['reply'])} | {case['why'] or 'same answer'} |")

    head = "\n| Chat | She said | Before | After | Working |\n|---|---|---|---|---|\n"
    counts = {name: len(rows) for name, rows in groups.items()}
    page = INTRO.format(n=len(log), b=before, a=after, **counts)
    page += "\n## 2. Told the wrong size\n" + head + "\n".join(groups["wrong"]) + "\n"
    page += "\n## 3. Given a size when no size was right\n\nShe asked about something else, left something out, or the right size can't be sold.\n"
    page += head + "\n".join(groups["guess"]) + "\n"
    page += "\n## 4. Already right\n\n<details><summary>Show the chats the old bot got right</summary>\n" + head + "\n".join(groups["right"]) + "\n\n</details>\n"
    (ROOT / "BEFORE_AFTER.md").write_text(page + EDGE, encoding="utf-8")
    print(f"BEFORE_AFTER.md: right {before['PASS']} -> {after['PASS']} of {len(log)}")


if __name__ == "__main__":
    main()
