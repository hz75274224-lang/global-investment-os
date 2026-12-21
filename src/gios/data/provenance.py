"""Source provenance and claim classification."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from enum import Enum
from urllib.parse import urlparse


class ClaimType(str, Enum):
    FACT = "fact"            # directly reported / observed
    FORECAST = "forecast"    # a projection about the future
    OPINION = "opinion"      # an author's judgement
    INFERENCE = "inference"  # our own deduction from evidence


@dataclass(frozen=True)
class SourceRecord:
    title: str
    publisher: str
    url: str
    published_on: date
    data_period: str
    retrieved_at: datetime
    claim_type: ClaimType

    def validate(self) -> None:
        if not self.title.strip() or not self.publisher.strip():
            raise ValueError("title and publisher are required")
        parsed = urlparse(self.url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("url must be an absolute http(s) URL")
        if not self.data_period.strip():
            raise ValueError("data_period is required (use 'n/a' only with a note)")
        if self.retrieved_at.date() < self.published_on:
            raise ValueError("retrieved_at cannot precede published_on")


def is_stale(record: SourceRecord, *, as_of: date, max_age_days: int) -> bool:
    if max_age_days < 0:
        raise ValueError("max_age_days must be non-negative")
    return (as_of - record.published_on).days > max_age_days
