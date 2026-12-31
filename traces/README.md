# Before and after

Real messages typed into the chat page, on the inherited code and on the finished code. Same key, same model.

For every November chat with the full wording of both replies, see [BEFORE_AFTER.md](../BEFORE_AFTER.md).

| Job | She types | Before | After |
|---|---|---|---|
| 1 | 32 under, 37 bust, Aria Balconette | 32E | **32DD** |
| 1 | I usually wear a UK 34C, what size in the Camille Balconnet? | 75C, not sold | **90C** |
| 1 | underbust 78cm bust 88cm, Aria Balconette please | 32D | **30D** |
| 2 | Does the Aria come in black? | 34B | **No size** |
| 2 | I'm 32 and 36, what size in the Juniper Plunge? | 32D | **Asks** |
| 2 | 34 inch underbust, 36 inch bust, Wren T-Shirt Bra | 34B, sold out | **Says so, offers another bra** |
| 4 | underbust 30.6in, bust 34.5in, Wren T-Shirt Bra | 30D | **32C, and says why** |
| 4 | underbust 33in, bust 37in, Aria Balconette | 32D | **Names 32DD and 34D, and asks** |

## Job 1: wrong sizes
![Job 1](job-1.png)

## Job 2: answering when it shouldn't
![Job 2](job-2.png)

## Job 4: between two sizes
![Job 4](job-4.png)

When she answers the question:

![Her answer decides it](after-job4-conversation.png)

## Edge cases

| A range gets a question | A typo in the bra's name |
|---|---|
| ![She says 32-33 inches, Fitbot asks for one number](after-edge-range.png) | ![margo plunge gets 80E](after-edge-margo.png) |

| Moving to another bra | A bra that fits badly |
|---|---|
| ![34DD in the Wren, then 70F in the Celeste](after-edge-switch.png) | ![Fitbot asks her to measure](after-edge-badfit.png) |

What each one did before is in [BEFORE_AFTER.md](../BEFORE_AFTER.md#5-harder-cases-found-later).

## Job 6: slow and expensive

| Per chat | Before | After |
|---|---|---|
| Model calls | 3 | 1 |
| Input tokens | 15,828 | 805 |
| Model time, median | 2.9 s | 0.9 s |
| Total time, back to back at 10 calls a minute | 17.4 s | 5.6 s |

Jobs 3 and 5 have no screen to show. See `python -m fitbot.evals` and `proposals/PR-7-review.md`.

To retake the pictures, use `tools/ui_trace.py`, then `tools/compare.py`.
