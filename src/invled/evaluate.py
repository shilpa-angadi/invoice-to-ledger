"""Measure field-extraction accuracy and reconciliation detection on held-out invoices."""

from __future__ import annotations

from dataclasses import dataclass

from invled.data import generate_dataset
from invled.model import Invoice
from invled.parse import parse_invoice
from invled.reconcile import reconcile


@dataclass(frozen=True)
class EvalReport:
    n: int
    n_parsed: int  # invoices the parser did not abstain on
    n_extracted_correct: int  # of parsed, how many matched gold exactly
    injected_errors: int  # bad-total invoices among the parsed ones
    errors_caught: int
    false_positives: int  # clean invoices wrongly flagged

    @property
    def coverage(self) -> float:
        return self.n_parsed / self.n if self.n else 0.0

    @property
    def extraction_accuracy(self) -> float:
        return self.n_extracted_correct / self.n_parsed if self.n_parsed else 0.0

    @property
    def recon_recall(self) -> float:
        return self.errors_caught / self.injected_errors if self.injected_errors else 1.0


def _fields_match(a: Invoice, b: Invoice) -> bool:
    return (
        a.vendor == b.vendor
        and a.invoice_no == b.invoice_no
        and a.date == b.date
        and a.currency == b.currency
        and a.line_items == b.line_items
        and a.subtotal == b.subtotal
        and a.tax == b.tax
        and a.total == b.total
    )


def run_eval(*, n: int = 60, seed: int = 7) -> EvalReport:
    samples = generate_dataset(n=n, seed=seed)
    n_extracted = 0
    n_parsed = 0
    injected_parsed = 0
    caught = 0
    false_pos = 0
    for s in samples:
        parsed = parse_invoice(s.text)
        if parsed is None:
            continue
        n_parsed += 1
        if _fields_match(parsed, s.gold):
            n_extracted += 1
        if not s.consistent:
            injected_parsed += 1
        verdict = reconcile(parsed)
        if not s.consistent and not verdict.ok:
            caught += 1
        if s.consistent and not verdict.ok:
            false_pos += 1
    return EvalReport(
        n=len(samples),
        n_parsed=n_parsed,
        n_extracted_correct=n_extracted,
        injected_errors=injected_parsed,
        errors_caught=caught,
        false_positives=false_pos,
    )
