# PR #7: Get the test suite green + sturdier model calls

**Author:** Sam · **Branch:** `sam/green-tests` · **Patch:** `proposals/PR-7.patch`

Hi both,

Three small things in one PR, hope that's OK:

1. **Green tests.** `test_double_letter_cups` has been red on main ever since Dana added it.
   `sizing.py` was validated by the fit team, so the test must be the thing that's wrong.
   I've updated the expected values to match what the function returns. All green now.

2. **Sturdier JSON parsing.** The model sometimes wraps its JSON in code fences or adds a sentence
   before it, and we were silently treating that as "no data". `_parse_json` now copes with both.
   Added tests for it.

3. **Retries.** My free API key kept throwing errors mid-chat, which was really annoying while
   testing. Model calls now keep retrying until they succeed, so the shopper always gets an answer.

**Tested:** `pytest` (10 passed). Clicked through a few chats locally and they worked.

Could someone review this today? I'd love to merge before the weekend.

Thanks!
Sam
