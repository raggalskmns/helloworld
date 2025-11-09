"""Data models for the baby tracker."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

ISO_FORMAT = "%Y-%m-%dT%H:%M:%S"


def parse_time(value: Optional[str]) -> str:
    """Parse *value* into an ISO formatted timestamp string."""
    if value:
        # Attempt to parse common datetime formats.
        for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%d %H:%M:%S", "%Y/%m/%d %H:%M", "%d-%m-%Y %H:%M"):
            try:
                return datetime.strptime(value, fmt).strftime(ISO_FORMAT)
            except ValueError:
                continue
        raise ValueError(
            "Unable to parse time. Use ISO format 'YYYY-MM-DD HH:MM' or provide full timestamp."
        )
    return datetime.now().strftime(ISO_FORMAT)


@dataclass
class FeedEntry:
    """Representation of a feeding session."""

    time: str = field(default_factory=lambda: datetime.now().strftime(ISO_FORMAT))
    amount_ml: Optional[float] = None
    side: Optional[str] = None
    notes: Optional[str] = None


@dataclass
class DiaperEntry:
    """Representation of a diaper change."""

    time: str = field(default_factory=lambda: datetime.now().strftime(ISO_FORMAT))
    change_type: str = "wet"
    notes: Optional[str] = None


@dataclass
class GrowthEntry:
    """Representation of a growth measurement."""

    time: str = field(default_factory=lambda: datetime.now().strftime(ISO_FORMAT))
    weight_kg: Optional[float] = None
    length_cm: Optional[float] = None
    head_circumference_cm: Optional[float] = None
    notes: Optional[str] = None
