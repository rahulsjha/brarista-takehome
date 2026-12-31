# Fitbot architecture

**The idea:** the AI reads, code decides, and when Fitbot is not sure, it asks.

To edit the diagrams, open [`fitbot.excalidraw`](fitbot.excalidraw) at [excalidraw.com](https://excalidraw.com). Line numbers in the pictures match the code when they were drawn (31 December 2026).

## 1. Requirements and core idea

![Her message, AI reads, code decides, reply](1-core-idea.png)

## 2. Which file calls which

![Browser, server files, AI model and data files](2-architecture.png)

| File | Job |
|---|---|
| `web/chat.js` | Sends her message, shows the reply and the size card |
| `fitbot/app.py` | The web address, `POST /api/chat` |
| `fitbot/pipeline.py` | Runs the steps in order |
| `fitbot/prompts.py` | The form the model fills in |
| `fitbot/llm.py` | The only file that talks to the model |
| `fitbot/advice.py` | Decides: a size, a question, or "we can't sell that" |
| `fitbot/sizing.py` | The size maths, and nothing else |
| `fitbot/catalogue.py` | Products, stock, and whether she really named a bra |
| `fitbot/store.py` | Writes one log line per chat |
| `fitbot/evals.py` | Checks the advice against known answers |

## 3. One message, step by step

![Twelve steps from her words to 32DD](3-one-message.png)

## 4. The decisions in `advice.py`

![Decision tree: most paths ask a question, one gives a size](4-decisions.png)
