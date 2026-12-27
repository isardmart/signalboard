"""POST signals, get the ranked roadmap."""

import os
from datetime import date

from fastapi import FastAPI, HTTPException
from pydantic_ai.exceptions import AgentRunError

from .classify import classify
from .models import Signal, Theme
from .ranking import rank

app = FastAPI(title="signalboard")


@app.post("/roadmap")
def roadmap(signals: list[Signal]) -> list[Theme]:
    if len({s.id for s in signals}) != len(signals):
        raise HTTPException(422, "Signal ids must be unique")
    if len(signals) > 500:
        raise HTTPException(422, "Send at most 500 signals per request")
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise HTTPException(503, "Set ANTHROPIC_API_KEY. The CLI has an offline demo.")
    try:
        labels = classify(signals)
    except AgentRunError as exc:
        raise HTTPException(502, "Classification failed") from exc
    return rank(signals, labels, date.today())
