"""Double-entry postings balance iff the invoice reconciles."""

from __future__ import annotations

from decimal import Decimal

from invled.ledger import is_balanced, to_ledger, total_credits, total_debits
from invled.model import Invoice, LineItem
from invled.reconcile import reconcile


def _invoice(total: str) -> Invoice:
    items = (LineItem("Widget", 2, Decimal("10.00")), LineItem("Gadget", 1, Decimal("30.00")))
    return Invoice("ACME", "INV-1", "2024-01-01", "USD", items, Decimal("50.00"), Decimal("5.00"), Decimal(total))


def test_consistent_invoice_reconciles_and_balances() -> None:
    inv = _invoice("55.00")
    assert reconcile(inv).ok
    entries = to_ledger(inv)
    assert is_balanced(entries)
    assert total_debits(entries) == Decimal("55.00")
    assert total_credits(entries) == Decimal("55.00")


def test_wrong_total_is_flagged_and_unbalanced() -> None:
    inv = _invoice("60.00")  # subtotal 50 + tax 5 should be 55, not 60
    result = reconcile(inv)
    assert not result.ok
    assert any("total" in issue for issue in result.issues)
    assert not is_balanced(to_ledger(inv))
