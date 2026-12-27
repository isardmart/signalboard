# signalboard

Customer calls, support tickets, sales notes and product analytics go in; a ranked list of problems comes out, each one traceable to the signals behind it.

It helps answer "what should we look at next?" with something better than whoever complained last.

## Example

From the eight sample signals:

```text
| # | theme                | score | accounts | ARR    | evidence   |
|---|----------------------|-------|----------|--------|------------|
| 1 | sso                  | 15.37 | 1        | 90,000 | s4         |
| 2 | export-drops-filters | 13.94 | 2        | 54,000 | s1, s2, s3 |
| 3 | import-mapping       | 9.62  | 2        | 21,000 | s5, s6     |
| 4 | dark-mode            | 2.51  | 1        | 15,000 | s7         |
```

## Features

- **Claude groups, arithmetic ranks.** The model names the underlying problem, its kind and severity. The order is computed by code you can read and change.
- **One vote per account.** A customer who writes ten tickets does not outvote two customers.
- **Revenue counts, logarithmically**, so large accounts matter without drowning everyone else.
- **Recent signals weigh more.**
- **Stable themes across batches.** Signals are sent 40 at a time, with the existing theme names passed forward.
- **Traceable.** Every theme lists the ids of its signals.

## How the score works

Each signal gets a weight:

```text
severity x recency x log10(10 + ARR)
```

- **Severity**: 1 (annoyance) counts 1, 2 counts 2, 3 (blocks the user's work) counts 4.
- **Recency**: halves every 30 days.
- **ARR**: annual revenue of the account.

A theme's score is the sum of the strongest weight from each account. Signals classified as praise are left out.

## Quick start

Requires Python 3.11 or later.

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
pytest
python -m signalboard.cli samples/signals.json --labels samples/labels.json --today 2026-12-23
```

macOS / Linux:

```bash
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
pytest
python -m signalboard.cli samples/signals.json --labels samples/labels.json --today 2026-12-23
```

This demo needs no API key. **The labels in `samples/labels.json` were written by hand; they are not model output.**

## Using Claude

Set `ANTHROPIC_API_KEY` in your shell (`$env:ANTHROPIC_API_KEY = "..."` in PowerShell, `export ANTHROPIC_API_KEY=...` in bash). The application does not load `.env` files itself. `LLM_MODEL` changes the model (default `claude-opus-5-6`).

```bash
python -m signalboard.cli samples/signals.json
```

| CLI option | Purpose |
|---|---|
| `--labels FILE` | Use saved classifications instead of calling the model |
| `--today YYYY-MM-DD` | Date used to measure recency (default: today) |

On Windows, if your signal files contain accents or other non-ASCII text, set `$env:PYTHONUTF8 = "1"` first.

## Input format

A JSON array of signals:

```json
[
  {
    "id": "s1",
    "source": "call",
    "account": "Orion",
    "arr": 48000,
    "day": "2026-12-15",
    "text": "We rebuild the monthly report by hand because export loses the filters."
  }
]
```

`source` is one of `call`, `ticket`, `sales` or `analytics`. Exports from a CRM, helpdesk or analytics tool only need mapping to these six fields; no connectors are included.

## API

```bash
uvicorn signalboard.api:app
```

`POST /roadmap` takes the same JSON array and returns the ranked themes (name, score, accounts, revenue, evidence). Interactive documentation is at `/docs`. The API always needs a key.

Errors: `422` invalid or duplicated ids, or more than 500 signals; `503` no API key; `502` classification failed.

## Project layout

| File | Contents |
|---|---|
| `signalboard/models.py` | Signal, classification and theme models |
| `signalboard/classify.py` | Batched classification with Claude |
| `signalboard/ranking.py` | The ranking formula |
| `signalboard/cli.py`, `signalboard/api.py` | Command line and HTTP interfaces |

## Limits

- The score is a conversation starter for a roadmap, not the roadmap. It knows nothing about effort.
- Grouping is the model's judgement; check the evidence of the themes you act on.
- There is no authentication or rate limiting on the API.
