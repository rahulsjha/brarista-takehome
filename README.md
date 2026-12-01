# Fitbot

Fitbot is the fit assistant on our shop. A shopper tells it her measurements and which bra she is
looking at, and it tells her which size to buy.

## How it works

Each shopper message goes through `fitbot/pipeline.py`:

1. **extract** - a model call reads the message into JSON
2. **convert** - a model call turns that into inches, or into a UK size
3. **size** - `fitbot/sizing.py` works out the size and converts it to the product's size system
4. **reply** - a model call writes the answer

Every chat is appended to `data/chat_log.jsonl` with timings and token counts.

## Notes from the previous engineer

- Our brands size in UK or EU. `sizing.to_system()` handles both.
- `sizing.py` was validated by the fit team in March 2024. Don't change it without their sign-off.
- Run the tests with `pytest`. They are all green.
- Each chat makes three model calls. It's a little slow but it has been fine.
- The chat page is plain HTML and JavaScript in `web/`. No build step.

## Layout

```
fitbot/      the app (pipeline, sizing, prompts, model client, web server)
web/         the chat page
tests/       pytest tests (they use a fake model, never a real one)
data/        products, last month's chats, orders and returns, complaints
docs/        the fit team's sizing rules
proposals/   changes waiting for review
```
