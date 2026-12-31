# Solution notes

**In short:** the model now only reads the message. Code does the units, sizing, stock check and reply. If Fitbot isn't sure, or can't sell the size, it says so and `size` is `null`.

## What I did, and in what order

1. Three AI agents in parallel, read-only: root causes, returns data, and evals/cost/PR-7.
2. Job 5 (PR-7 review), then job 1 (sizing), as everything else needs a correct size.
3. Jobs 2, 4 and 6 together, because all three rebuild the same pipeline. Then job 3.

## What I found (job 1)

29 of the 40 November chats were wrong: a wrong size, a guess, or one we can't sell.

- **Cup table** had no DD, FF or GG. Hazelwick DD and up: 50% returned, against 22% for A to D.
- **Maison Verre** is stocked in French sizes but labelled EU, so bands came out three sizes too small. 248 of 271 orders came back.
- **Units:** 1 inch was 2.5 cm, not 2.54. Missing units were read as inches.
- **Python's `round()`** sends 33 in to a 32 band and 31 in to a 32 band. Ties now always go up.
- **No information** meant a guessed 34B. Stock was never checked.

## Decisions and trade-offs

- **One model call, replies from templates.** Plainer wording, but the reply can't contradict the size. The old one did (`traces/before-job2-out-of-stock.png`: 36B in the text, 34B on the card).
- **Between bands (job 4):** the fit note decides. On a true-to-size bra Fitbot names both sizes and asks how she likes her band. If she and the fit note disagree, it asks.
- **Sold out:** `null`, plus another bra that has her size. I don't push a sister size on someone who isn't between bands.
- **The page sends earlier messages** in an optional `history` field, so "snug please" works as an answer.

## Assumptions

- The October 2026 rule book beats `sizing.py`'s March 2024 sign-off. **The fit team should still confirm the change.**
- No unit: 78 can only be cm and 32 only inches, so Fitbot uses that and says so. Bare "32 and 36" gets a question.
- "75C" with no country could be EU or French, so it asks.

## Numbers

| | Before | After |
|---|---|---|
| November chats answered correctly | 11 of 40 | **40 of 40** |
| All eval cases, live | - | **76 of 76**, 0 wrong sizes |
| 80 harder edge cases | - | 77 live with 1 wrong size, then fixed: **79, 0 wrong** |
| Model calls per chat | 3 | 1 |
| Input tokens per chat | 15,828 | 805 (-95%) |
| Model time, median | 2.9 s | 0.9 s (-70%) |
| Time in the page, back to back at 10 RPM | 17.4 s | 5.6 s (-68%) |

- Speed and cost: 9 live chats before, 10 after, same key and model. Most page time is the rate limit; a lone chat went from 13.5 s to 0.9 s.
- Between bands, where the fit note decides: 40.5% returned before, about 17% expected (`python -m tools.between_sizes`, 205 orders). That is an estimate from past orders. "Runs large, smaller band" is only 16 of them.
- **Check the advice:** `python -m fitbot.evals`, or `--replay` for an instant check with no key. Before and after pictures: `traces/README.md`.

## Where AI was wrong, or where it was overruled

- An agent wanted true-to-size shoppers sent down a band (15% against 26% returned). That contradicts the rule book on 284 orders, so Fitbot asks.
- The live model invented "EU" for a plain "75C". Code now ignores a country that isn't in her message.
- AI wrote a sold-out size as the right answer to one eval case. The case was fixed, not the code.

## What I skipped, and why

- Friendlier, model-written replies: a second call would have cost most of the speed gain.
- Questions about colour or delivery: we have no data, so Fitbot says so.

## What I would do next

- Fit team sign-off, then an A/B test of the between-bands rule on real returns.
- Run the evals in CI, and add every new complaint as a case.
