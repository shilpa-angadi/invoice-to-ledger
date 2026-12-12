"""Held-out evaluation numbers are pinned, and the gate behaves."""

from __future__ import annotations

from invled.evaluate import EvalReport, run_eval
from invled.gate import check_gate


def test_measured_numbers_are_pinned() -> None:
    r = run_eval()
    assert r.n == 60
    assert r.n_parsed == 45  # the 4th layout (15 invoices) abstains
    assert abs(r.coverage - 0.75) < 1e-9
    assert r.extraction_accuracy == 1.0  # exact on every parsed invoice
    assert r.recon_recall == 1.0  # every bad total among parsed invoices is caught
    assert r.false_positives == 0


def test_gate_passes_on_measured_report() -> None:
    assert check_gate(run_eval()).passed


def test_gate_fails_on_missed_error() -> None:
    bad = EvalReport(n=60, n_parsed=45, n_extracted_correct=45, injected_errors=8, errors_caught=6, false_positives=0)
    result = check_gate(bad)
    assert not result.passed
    assert any("recall" in r for r in result.reasons)


def test_gate_fails_on_low_coverage() -> None:
    bad = EvalReport(n=60, n_parsed=30, n_extracted_correct=30, injected_errors=5, errors_caught=5, false_positives=0)
    assert not check_gate(bad).passed
