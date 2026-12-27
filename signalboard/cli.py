"""python -m signalboard.cli SIGNALS.json [--today YYYY-MM-DD] [--labels LABELS.json]"""

import argparse
import os
from datetime import date
from pathlib import Path

from pydantic import TypeAdapter

from .classify import classify
from .models import Classifications, Signals, Theme
from .ranking import rank


def render(themes: list[Theme]) -> str:
    lines = ["| # | theme | score | accounts | ARR | evidence |", "|---|---|---|---|---|---|"]
    for position, t in enumerate(themes, 1):
        lines.append(
            f"| {position} | {t.name} | {t.score} | {len(t.accounts)} | {t.revenue:,.0f} "
            f"| {', '.join(t.evidence)} |"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="signalboard")
    parser.add_argument("signals", type=Path)
    parser.add_argument("--today", type=date.fromisoformat, default=date.today())
    parser.add_argument("--labels", type=Path, help="use saved classifications instead of the model")
    args = parser.parse_args(argv)

    signals = TypeAdapter(Signals).validate_json(args.signals.read_text(encoding="utf-8-sig"))
    if args.labels:
        labels = Classifications.model_validate_json(args.labels.read_text(encoding="utf-8-sig")).items
    elif os.getenv("ANTHROPIC_API_KEY"):
        labels = classify(signals)
    else:
        parser.error("set ANTHROPIC_API_KEY, or pass --labels samples/labels.json to try the sample")
    print(render(rank(signals, labels, args.today)))


if __name__ == "__main__":
    main()
