**Requesting changes.** Thanks Sam. The write-up made this easy to review, and you're right that we silently treat odd model output as "no data". Could you split this into three PRs? One part is close, one needs reverting and one needs dropping.

**1. Test change (`tests/test_sizing.py`): please revert. This is the blocker.**
The fit team's rule book (`docs/sizing-notes.md`, October 2026) says a 5 in difference is DD, 6 is E and 8 is FF. Dana's test matches it. `sizing.py` doesn't: `UK_CUPS` is missing DD, FF and GG, and its sign-off dates from March 2024. So the red test had found a real bug, the one behind complaints T-501 (told 32E, needed 32DD) and T-502 (told 38J, which we don't sell). Merging this would lock that bug in. I'll fix `sizing.py` instead and ask the fit team to confirm it.

**2. JSON parsing (`_parse_json`): good idea, happy to take it on its own.**
- First `{` to last `}` still returns `{}` if the model adds a second object or a `}` in a sentence afterwards. `json.JSONDecoder().raw_decode` from the first `{` handles both.
- Please add tests for those, plus cut-off JSON. The code-fence test already passes on main.

**3. Retries (`while True`): please drop.**
- `llm.complete` already tries 4 times with backoff.
- `except Exception` also catches a missing key, a rejected request and our own bugs. None of those fix themselves, so the shopper waits forever and never sees the error.
- It would keep calling on a shared key with a spending cap.

If your key fails a lot, let's tune the backoff in `llm.py`.

On "10 passed": those tests use a fake model, and none of them covers the retry loop, so green doesn't tell us much here.

Happy to pair on the parsing PR. It could go in today.
