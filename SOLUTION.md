# Fitbot: solution notes

**The model now only reads the message. Code does the sizing, stock check and reply.** If Fitbot is unsure, or can't sell the size, it says so and `size` is `null`.

| | Before | After |
|---|---|---|
| November chats answered correctly | 11 of 40 | **40 of 40** |
| All test chats, real model | not measured | **155 of 156**, 0 wrong sizes |
| Input tokens per chat | 15,828 | **805** (-95%) |
| Model time per chat, median | 2.9 s | **0.9 s** (-70%) |
| Total time, back to back at 10 calls a minute | 17.4 s | **5.6 s** (-68%) |

Speed and cost: 9 chats before, 10 after, same key and model. **See:** [every reply, before and after](BEFORE_AFTER.md) · [screenshots](traces/README.md) · [diagrams](docs/architecture/README.md)

## The six jobs, in the order I did them

| Job | What I found | What I did |
|---|---|---|
| 5. PR-7 | It changed the test to match the bug | [Review](proposals/PR-7-review.md): revert the test, keep the JSON parsing, drop the retry loop |
| 1. Wrong sizes | No DD, FF or GG; French stock labelled EU; 2.5 cm to the inch; ties rounded down | Fixed all four. A mislabelled brand now stops the app starting |
| 2. Guessing | No details meant 34B; stock never checked | It asks, or offers another bra in her size |
| 4. Between sizes | 46% returned, 27% for others | The bra's fit note decides, otherwise it asks her |
| 6. Slow, costly | Three calls, full catalogue in each | One call, product names only |
| 3. Know first | Tests used a fake model | `python -m fitbot.evals` checks real advice |

## Decisions and assumptions

- **Replies are templates:** plainer, but they can't contradict the size.
- **The October 2026 rule book beats the March 2024 sign-off** in `sizing.py`. The fit team should confirm.
- **No unit:** 78 can only be cm and 32 only inches. Bare "32 and 36", or "75C" with no country, gets a question. A plain "34G" is read as UK.

## Where AI was wrong

- It wanted every true-to-size shopper sized down, against the rule book. I overruled it: Fitbot asks.
- The live model invented "EU" for a plain "75C". Code now ignores a country she didn't mention.
- It wrote a sold-out size as a correct test answer. I fixed the case, not the code.

## Skipped, and next

- **Skipped:** model-written replies (a second call), and colour or delivery answers (no data).
- **Next:** fit team sign-off, then an A/B test. Returns should fall from 40.5% to about 17% where the fit note decides, but that is an estimate from 205 past orders.
