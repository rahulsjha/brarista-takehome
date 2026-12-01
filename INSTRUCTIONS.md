# Fitbot take-home

Thank you for taking this on. Please read this page fully before you start. It takes five minutes.

Fitbot is a small fit assistant for a made-up lingerie shop. You are inheriting it from an engineer
who has left. It has problems. Your job is to make it better.

The brands, products, shoppers and sizing rules are all made up for this exercise.

## What we want to see

**Use AI. As much as you can.** Claude Code, Cursor, Copilot, ChatGPT, several agents at once,
whatever you would use on the job. This is not a test of what you can type from memory. We are
hiring for engineering judgement and skill with AI together, so we want to see both: what you
asked it, what you accepted, and where you pushed back because you understood the problem better
than it did.

**There is more here than fits in 2 hours if you do one job after another.** That is deliberate.
Decide what matters most, plan the order, run things in parallel where you can, and stop when
your time is up. Unfinished is expected. Tell us what you skipped and why.

## Ground rules

1. **2.5 hours in total**, from opening the start link to submitting. That includes setup and
   uploading, so plan for about 2 hours of work. Stop when the time is up, even mid-job.
2. **Commit as you go**, with real commit messages. We read the history.
3. **If something is unclear, decide, write the assumption down in `SOLUTION.md`, and move on.**
   Please don't email to ask. Making the call is part of the job.
4. **A job is done when it works for a shopper in the chat page**, not when a function returns the
   right value.
5. **Numbers, not adjectives.** "Faster" means little. "8.2s to 3.1s over 15 chats" means a lot.

## Setup (about 5 minutes)

You need Python 3.10 or newer, git, and the API key shown on the page where you downloaded this
pack. Please build against that key and the default model in `.env.example`. That is what we mark
with.

Mac or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Then:

1. Open `.env` and add your API key. The file explains the other settings.
2. Check the key works: `python -m fitbot.check`
3. Run the tests: `pytest` (one test fails. That is how we inherited it.)
4. Start Fitbot: `uvicorn fitbot.app:app --reload`
5. Open http://localhost:8000 and try it.

Fitbot spaces its model calls to stay under `LLM_RPM` in `.env`, so chats are slow to begin with.
The key is shared and has a spending cap, so please don't run anything in a tight loop.

## Where things are

| Path | What it is |
|---|---|
| `README.md` | Notes from the previous engineer |
| `docs/sizing-notes.md` | The fit team's current rule book for sizing |
| `fitbot/` | The app |
| `web/` | The chat page |
| `tests/` | The tests |
| `data/products.json` | The catalogue |
| `data/chat_log_november.jsonl` | Every chat from last month |
| `data/orders.csv` | Orders and returns since August |
| `data/complaints.md` | A sample of complaints |
| `proposals/` | A teammate's change, waiting for review |

## The jobs

### 1. "The size advice is sometimes wrong"

Customers say Fitbot sometimes recommends the wrong size. Find out why, and fix it at the root.

### 2. "It answers when it shouldn't"

Fitbot always gives a size, even when it hasn't been told enough, and it recommends sizes we can't
sell. A good fitter checks, or asks. Make Fitbot do the same. How it decides, what it checks, what
it asks and when it stops are yours to design.

### 3. "We found out from our customers"

We only learned about these problems from complaints. Make it so that one command tells us whether
Fitbot's advice is right, so we know before customers do. It should still be useful after someone
changes a prompt or the model.

### 4. "Between two sizes"

Shoppers who fall between two sizes send more back. Make this better. What "better" means is for
you to work out.

### 5. Sam's pull request

Sam has a change waiting for review: `proposals/PR-7.md` (branch `sam/green-tests`, or
`proposals/PR-7.patch`). Write your reply in `proposals/PR-7-review.md`, exactly as you would post
it on the pull request.

### 6. "Slow and expensive"

Each chat takes too long and costs too much. Cut both by at least half without making the advice
worse. Show before and after.

## How we mark it

We read your `SOLUTION.md`, your code, your commits and your AI chats.

**We also test your Fitbot on shopper messages you have not seen.** They are worded the way real
shoppers write, and we run them with the same key and model you were given. So that we can do this:

- Keep `POST /api/chat` accepting `{"message": "..."}`.
- Return JSON with `reply` and `size`. Set `size` to `null` whenever Fitbot is not recommending a
  size.
- Each hidden message is a new conversation.

A wrong size counts against you far more than a question back to the shopper.

## What to send back

One zip file, named `firstname-lastname.zip` and under 10 MB, containing:

1. **The project folder with its git history** (the `.git` folder). Leave out `.venv` and `.env`.
   Your `.env` holds your API key, so please make sure it is not in the zip.
2. **`SOLUTION.md`, filled in.** This is the first thing we read. Keep it under a page. Notes and
   bullet points are fine. It does not need to be polished.
3. **An `ai-chats/` folder with every AI conversation you used, in full.** Please don't tidy them
   up. The messy middle is the useful part. If you ran several sessions or agents, include them all.

How to get your chats:

| Tool | How |
|---|---|
| Claude Code | Copy this project's session files (`.jsonl`) from `~/.claude/projects/`. You can also run `/export` inside each session |
| Cursor | Open the chat, then use Export Chat in the chat menu |
| Copilot in VS Code | Command Palette, then "Chat: Export Chat" |
| ChatGPT, Claude or Gemini in the browser | Create a share link for each chat and list the links in `ai-chats/links.txt` |
| Anything else | Copy the whole conversation into a text file |

To zip it on Mac or Linux, from the folder above the project:

```bash
zip -r firstname-lastname.zip fitbot-takehome -x "*/.venv/*" "*/.env" "*/__pycache__/*"
```

On Windows, delete the `.venv` folder, move `.env` somewhere else, then right-click the project
folder and choose "Compress to ZIP file".

Upload the zip with the submit link in your email. Your time stops when you submit.

Good luck, and enjoy it.
