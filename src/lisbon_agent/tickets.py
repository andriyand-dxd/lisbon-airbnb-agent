"""Load stranded-guest tickets from the incident CSV."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path


def _dt(value: str) -> datetime | None:
    return datetime.fromisoformat(value.replace("Z", "+00:00")) if value else None


@dataclass(frozen=True)
class Ticket:
    ticket_id: str
    opened_at: datetime
    reservation_id: str
    guest_name: str
    guest_language: str
    original_listing_id: str
    neighborhood: str
    property_type: str
    bedrooms: int
    party_size: int
    check_in_date: date
    check_out_date: date
    nightly_price: Decimal
    total_paid: Decimal
    host_id: str
    host_cancelled_at: datetime | None
    host_last_reply_at: datetime | None
    guest_requested: str
    guest_message: str

    @property
    def nights(self) -> int:
        return (self.check_out_date - self.check_in_date).days

    @property
    def refund_cap(self) -> Decimal:
        """A refund never exceeds what the guest actually paid."""
        return self.total_paid

    @property
    def price_ceiling(self) -> Decimal:
        """Highest nightly price a comparable home may have: 120% of the original."""
        return (self.nightly_price * Decimal("1.20")).quantize(Decimal("0.01"))

    @classmethod
    def from_row(cls, row: dict[str, str]) -> "Ticket":
        # The CSV's expected_outcome column (an answer key) is deliberately ignored.
        return cls(
            ticket_id=row["ticket_id"],
            opened_at=_dt(row["opened_at"]),
            reservation_id=row["reservation_id"],
            guest_name=row["guest_name"],
            guest_language=row["guest_language"],
            original_listing_id=row["original_listing_id"],
            neighborhood=row["neighborhood"],
            property_type=row["property_type"],
            bedrooms=int(row["bedrooms"]),
            party_size=int(row["party_size"]),
            check_in_date=date.fromisoformat(row["check_in_date"]),
            check_out_date=date.fromisoformat(row["check_out_date"]),
            nightly_price=Decimal(row["nightly_price"]),
            total_paid=Decimal(row["total_paid"]),
            host_id=row["host_id"],
            host_cancelled_at=_dt(row["host_cancelled_at"]),
            host_last_reply_at=_dt(row["host_last_reply_at"]),
            guest_requested=row["guest_requested"],
            guest_message=row["guest_message"],
        )


def load_tickets(path: str | Path) -> list[Ticket]:
    with open(path, encoding="utf-8", newline="") as f:
        return [Ticket.from_row(row) for row in csv.DictReader(f)]
