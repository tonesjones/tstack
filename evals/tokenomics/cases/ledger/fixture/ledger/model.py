"""Shared types."""
from dataclasses import dataclass
from datetime import date


class LedgerError(Exception):
    """A problem with input data."""


@dataclass(frozen=True)
class Txn:
    date: date
    description: str
    amount: int  # cents; spending is negative
    account: str
    category: str = ""
