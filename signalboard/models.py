"""Signals in, classifications from the model, ranked themes out."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Signal(BaseModel):
    id: str
    source: Literal["call", "ticket", "sales", "analytics"]
    account: str
    arr: float = Field(ge=0, description="Annual revenue of the account")
    day: date
    text: str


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
