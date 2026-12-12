"""Typed invoice and ledger structures. Money is Decimal, never float."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class LineItem:
    description: str
    quantity: int
    unit_price: Decimal

    @property
    def amount(self) -> Decimal:
        return (self.unit_price * self.quantity).quantize(Decimal("0.01"))


@dataclass(frozen=True)
class Invoice:
    vendor: str
    invoice_no: str
    date: str  # ISO 'YYYY-MM-DD'
    currency: str
    line_items: tuple[LineItem, ...]
    subtotal: Decimal  # as stated on the document
    tax: Decimal
    total: Decimal


@dataclass(frozen=True)
class LedgerEntry:
    account: str
    debit: Decimal
    credit: Decimal
