# Fitbot

Fitbot is the fit assistant on our shop. A shopper tells it her measurements and which bra she is
looking at. It tells her which size to buy, or asks when it can't be sure.

**The idea:** the AI reads, code decides, and when Fitbot is not sure, it asks.

![Which file calls which](docs/architecture/2-architecture.png)

## Start it

You need Python 3.10 or newer and an API key. On Mac or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env              # then put your key in .env
python -m fitbot.check            # is the key working?
uvicorn fitbot.app:app --reload   # open http://localhost:8000
```

On Windows (PowerShell), the first, second and fourth lines are `py -m venv .venv`, `.venv\Scripts\Activate.ps1`
and `copy .env.example .env`.

`.env` holds your key and is never committed.

## Live version

https://fitbot-takehome.vercel.app runs on Vercel, with the settings from `.env` stored there as environment variables.

- `api/index.py` starts the app, and `.vercelignore` makes sure only the files it needs are uploaded.
- To deploy again: `vercel deploy --prod`.
- Chat logs are not kept there, because Vercel's disk is temporary. The 10-a-minute limit applies per server, not in total.

## How it works

1. **Read:** one model call turns her message into facts (`fitbot/prompts.py`). It never does maths.
2. **Decide:** `fitbot/advice.py` applies the fit team's rules, checks stock and writes the reply.
   The size maths is in `fitbot/sizing.py` and follows `docs/sizing-notes.md`.
3. **Log:** each answered chat becomes one line in `data/chat_log.jsonl`, with timings, token counts and the reason
   for the answer.

One message step by step, and every decision: [the architecture page](docs/architecture/README.md).

## The API

`POST /api/chat`

| | Field | Meaning |
|---|---|---|
| Send | `message` | What she typed |
| Send, optional | `history` | Her earlier messages, oldest first, to continue a chat |
| Get | `reply` | What to show her |
| Get | `size` | The size to buy, or `null` when Fitbot is asking or can't sell her size |

```bash
curl -s localhost:8000/api/chat -H 'Content-Type: application/json' \
  -d '{"message": "32 under, 37 bust, Aria Balconette"}'
```

The answer has `"size": "32DD"`. It also carries `product_id` and `product_name`.

## Is the advice right?

| What you changed | Run | Needs a key |
|---|---|---|
| Any code | `python -m pytest` | no |
| Rules, sizing or stock | `python -m fitbot.evals --replay` and `python -m fitbot.evals --edge --replay` | no |
| The prompt or the model | `python -m fitbot.evals` and `python -m fitbot.evals --edge` (about 8 minutes each at 10 RPM) | yes |

- **Main cases:** `evals/golden.jsonl`, 76 messages. When a complaint comes in, add it there first.
- **Harder cases:** `evals/edge_cases.jsonl`, 80 chats with odd wording, tricks and several messages.
- `--replay` re-checks the rules on what the model read last time, so it takes about a second.

## Where things are

| Path | What it is |
|---|---|
| `SOLUTION.md` | What was changed, why, and the results |
| `BEFORE_AFTER.md` | The old and new reply to every November chat. Rebuild it with `python -m tools.before_after` |
| `docs/sizing-notes.md` | The fit team's rule book |
| `docs/architecture/` | Four diagrams, and the Excalidraw file to edit them |
| `fitbot/` | The server |
| `web/` | The chat page: plain HTML and JavaScript, no build step |
| `data/` | Products, past orders, complaints and chat logs |
| `tests/`, `evals/` | Code tests, and example chats with the right answers |
| `tools/` | Screenshots, the between-sizes numbers and the before and after page |
| `traces/` | Before and after screenshots |
| `proposals/` | Sam's PR-7 and our review |

## Good to know

- Brands use UK, EU or French sizes. Fitbot won't start if a product's stock doesn't match its `size_system`.
- `LLM_RPM` in `.env` spaces out the model calls. At 10 a minute, back-to-back chats wait about 6 seconds.
- Fitbot handles one bra at a time. If she names two, it asks which to start with.
