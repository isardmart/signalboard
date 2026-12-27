"""Priority is arithmetic you can argue with, not a model's opinion."""

import math
from datetime import date

from .models import Classification, Signal, Theme

SEVERITY = {1: 1.0, 2: 2.0, 3: 4.0}
HALF_LIFE_DAYS = 30


def recency(day: date, today: date) -> float:
    return 0.5 ** (max((today - day).days, 0) / HALF_LIFE_DAYS)


def rank(signals: list[Signal], classifications: list[Classification], today: date) -> list[Theme]:
    """One vote per account and theme (its strongest), weighted by the log of its revenue."""
    by_id = {s.id: s for s in signals}
    votes: dict[str, dict[str, float]] = {}
    evidence: dict[str, list[str]] = {}
    revenue: dict[str, dict[str, float]] = {}

    for c in classifications:
        if c.kind == "praise":
            continue
        signal = by_id[c.signal_id]
        weight = SEVERITY[c.severity] * recency(signal.day, today) * math.log10(10 + signal.arr)
        accounts = votes.setdefault(c.theme, {})
        accounts[signal.account] = max(accounts.get(signal.account, 0), weight)
        evidence.setdefault(c.theme, []).append(signal.id)
        revenue.setdefault(c.theme, {})[signal.account] = signal.arr

    themes = [
        Theme(
            name=name,
            score=round(sum(accounts.values()), 2),
            accounts=sorted(accounts),
            revenue=sum(revenue[name].values()),
            evidence=evidence[name],
        )
        for name, accounts in votes.items()
    ]
    return sorted(themes, key=lambda t: (-t.score, t.name))
