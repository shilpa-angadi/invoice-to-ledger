"""Turn an invoice into double-entry ledger postings."""

from __future__ import annotations

from decimal import Decimal

from invled.model import Invoice, LedgerEntry

_ZERO = Decimal("0.00")


def to_ledger(inv: Invoice) -> list[LedgerEntry]:
    """Debit expenses and tax, credit accounts payable for the stated total."""
    return [
        LedgerEntry("Expenses", inv.subtotal, _ZERO),
        LedgerEntry("Tax Receivable", inv.tax, _ZERO),
        LedgerEntry("Accounts Payable", _ZERO, inv.total),
    ]


def total_debits(entries: list[LedgerEntry]) -> Decimal:
    return sum((e.debit for e in entries), _ZERO)


def total_credits(entries: list[LedgerEntry]) -> Decimal:
    return sum((e.credit for e in entries), _ZERO)


def is_balanced(entries: list[LedgerEntry]) -> bool:
    return total_debits(entries) == total_credits(entries)
