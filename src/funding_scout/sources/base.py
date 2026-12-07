"""Common format shared by all funding sources."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class FundingCall:
    call_id: str
    title: str
    source: str  # e.g. "horizon_europe", "dfg", "bmftr"
    description: str | None = None
    deadline: str | None = None  # ISO date, e.g. "2026-12-31"
    status: str | None = None  # "open", "forthcoming" or "closed"
    url: str | None = None
    language: str = "en"
    search_term: str | None = None
    ingestion_timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


class FundingSource(ABC):
    """Every source implements fetch() and returns a list of FundingCall."""

    name: str

    @abstractmethod
    def fetch(self) -> list[FundingCall]: ...
