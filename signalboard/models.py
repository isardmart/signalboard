"""Signals in, classifications from the model, ranked themes out."""

from datetime import date
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field


class Signal(BaseModel):
    id: str
    source: Literal["call", "ticket", "sales", "analytics"]
    account: str
    arr: float = Field(ge=0, description="Annual revenue of the account")
    day: date
    text: str


def _unique_ids(signals: list[Signal]) -> list[Signal]:
    if len({s.id for s in signals}) != len(signals):
        raise ValueError("Signal ids must be unique")
    return signals


Signals = Annotated[list[Signal], AfterValidator(_unique_ids)]


class Classification(BaseModel):
    model_config = ConfigDict(extra="forbid")

    signal_id: str
    theme: str = Field(description="Short kebab-case name of the underlying problem")
    kind: Literal["bug", "friction", "missing", "praise"]
    severity: Literal[1, 2, 3] = Field(description="3 blocks the user's work, 1 is an annoyance")


class Classifications(BaseModel):
    model_config = ConfigDict(extra="forbid")

    items: list[Classification]


class Theme(BaseModel):
    name: str
    score: float
    accounts: list[str]
    revenue: float
    evidence: list[str]
