"""Arithmetic checks on an invoice: do the lines, subtotal, tax and total agree?"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from invled.model import Invoice


@dataclass(frozen=True)
class ReconResult:
    ok: bool
    issues: tuple[str, ...]


def reconcile(inv: Invoice) -> ReconResult:
    issues: list[str] = []
    computed_subtotal = sum((it.amount for it in inv.line_items), Decimal("0.00")).quantize(Decimal("0.01"))
    if computed_subtotal != inv.subtotal:
        issues.append(f"subtotal {inv.subtotal} != sum of line amounts {computed_subtotal}")
    if (inv.subtotal + inv.tax).quantize(Decimal("0.01")) != inv.total:
        issues.append(f"subtotal + tax {inv.subtotal + inv.tax} != total {inv.total}")
    return ReconResult(ok=not issues, issues=tuple(issues))
