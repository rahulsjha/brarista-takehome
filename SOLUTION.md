# Fitbot: solution notes

## 1. Summary

The model now only reads the shopper's message. Code does the units, sizing, stock check and reply. When Fitbot is unsure, or cannot sell the size, it says so and `size` is `null`.

| Measure | Before | After |
|---|---|---|
| November chats answered correctly | 11 of 40 | **40 of 40** |
| Main eval cases, live | not measured | **76 of 76**, 0 wrong sizes |
| Harder edge cases | not measured | **79 of 80**, 0 wrong sizes ¹ |
| Model calls per chat | 3 | **1** |
| Input tokens per chat | 15,828 | **805** (-95%) |
| Model time, median | 2.9 s | **0.9 s** (-70%) |
| Page time, back to back at 10 RPM | 17.4 s | **5.6 s** (-68%) |

¹ The live run scored 77, with 1 wrong size. I fixed the code and re-scored the same model answers.
Speed and cost: 9 live chats before, 10 after, same key and model.

**Evidence:** [every reply, before and after](BEFORE_AFTER.md) · [screenshots](traces/README.md) · [PR-7 review](proposals/PR-7-review.md)

## 2. Architecture

![Which file calls which](docs/architecture/2-architecture.png)

[All four diagrams](docs/architecture/README.md), including one message step by step and the decision tree · [editable Excalidraw file](docs/architecture/fitbot.excalidraw)

## 3. The six jobs, in the order I did them

| Job | Root cause or finding | Result |
|---|---|---|
| 5. Review PR-7 | It changed the test to match the bug | Revert the test, keep the JSON parsing, drop the endless retry |
| 1. Wrong sizes | No DD, FF or GG cups; French stock labelled EU; 2.5 cm to the inch; ties rounded down | All fixed, and a mislabelled brand now stops the app at start-up |
| 2. Guessing | No information meant 34B; stock never checked | Asks, or offers another bra that has her size |
| 4. Between sizes | 46% of these orders returned, 27% of others | The fit note decides, otherwise it asks her |
| 6. Slow and costly | Three calls, full catalogue in each | One call, product names only |
| 3. Know first | Tests used a fake model | `python -m fitbot.evals` checks real advice (`--replay` needs no key) |

## 4. Decisions

- **Replies come from templates.** They are plainer, but can never contradict the size.
- **True to size and between bands:** Fitbot names both sizes and asks. The rule book says go up, the orders favour down.
- **Sold out:** `null`, plus another bra in her size.
- **Optional `history` field:** lets "snug please" work as an answer. `{"message"}` alone still works.

## 5. Assumptions

- The October 2026 rule book replaces the March 2024 sign-off in `sizing.py`. **The fit team should confirm.**
- With no unit, 78 can only be cm and 32 only inches. Bare "32 and 36" gets a question.
- "75C" with no country could be EU or French, so Fitbot asks.

## 6. Where AI was wrong, or overruled

- It wanted to size every true-to-size shopper down, against the rule book. Overruled.
- The live model invented "EU" for a plain "75C". Code now ignores a country she did not mention.
- It wrote a sold-out size as a correct eval answer. I fixed the case, not the code.

## 7. Limits and next steps

- **Between bands:** returns should fall from 40.5% to about 17% where the fit note decides. That is an estimate from 205 past orders, not a test.
- **Skipped:** model-written replies (a second call) and colour or delivery answers (no data).
- **Next:** fit team sign-off, an A/B test on real returns, evals in CI.
