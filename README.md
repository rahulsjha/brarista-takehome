# Fitbot

Fitbot is the fit assistant on our shop. A shopper tells it her measurements and which bra she is
looking at. It tells her which size to buy, or asks when it can't be sure.

## How it works

1. **Read** - one model call turns her message into facts (`fitbot/prompts.py`). It never does maths.
2. **Advise** - `fitbot/advice.py` applies the fit team's rules, checks stock and writes the reply.
   The size maths is in `fitbot/sizing.py` and follows `docs/sizing-notes.md`.

`POST /api/chat` takes `{"message": "..."}` and returns `reply` and `size`. `size` is `null` when
Fitbot is asking or can't sell her size. Send her earlier messages as `"history": [...]` to continue a chat.

Every chat is appended to `data/chat_log.jsonl` with timings, token counts and the reason for the answer.

## How it works

See [the architecture page](docs/architecture/README.md): four diagrams, and an Excalidraw file you can edit.

## Is the advice right?

| Command | When | Needs a key |
|---|---|---|
| `pytest` | after any code change | no |
| `python -m fitbot.evals --replay` | after changing the rules, sizing or stock | no |
| `python -m tools.before_after` | to rebuild `BEFORE_AFTER.md`, the old and new reply to every November chat | no |
| `python -m fitbot.evals --edge` | the same, for odd wording, tricks and whole conversations | yes |
| `python -m fitbot.evals` | after changing the prompt or the model (about 8 minutes at 10 RPM) | yes |

Cases are in `evals/golden.jsonl` and `evals/edge_cases.jsonl` (add `--replay` to either). When a complaint comes in, add it there first.

## Good to know

- Brands size in UK, EU or French sizes. Fitbot won't start if a product's stock doesn't match its `size_system`.
- `tools/ui_trace.py` takes screenshots of real chats in the page. `traces/` has before and after.
- The chat page is plain HTML and JavaScript in `web/`. No build step.
