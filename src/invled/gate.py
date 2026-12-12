"""The eval gate: extraction stays accurate and every injected error is caught.

A finance tool that misses a bad total is worse than useless, so the gate demands
perfect reconciliation recall and zero false positives (on correctly-parsed
invoices) alongside an extraction-accuracy floor set below the measured value.
"""

from __future__ import annotations

from dataclasses import dataclass

from invled.evaluate import EvalReport

MIN_EXTRACTION_ACCURACY = 0.95
MIN_COVERAGE = 0.70


@dataclass(frozen=True)
class GateResult:
    passed: bool
    reasons: tuple[str, ...]


def check_gate(
    report: EvalReport,
    *,
    floor: float = MIN_EXTRACTION_ACCURACY,
    min_coverage: float = MIN_COVERAGE,
) -> GateResult:
    reasons: list[str] = []
    if report.coverage < min_coverage:
        reasons.append(f"coverage {report.coverage:.3f} < floor {min_coverage}")
    if report.extraction_accuracy < floor:
        reasons.append(f"extraction accuracy {report.extraction_accuracy:.3f} < floor {floor}")
    if report.recon_recall < 1.0:
        reasons.append(
            f"reconciliation recall {report.recon_recall:.3f} < 1.0 ({report.errors_caught}/{report.injected_errors})"
        )
    if report.false_positives > 0:
        reasons.append(f"{report.false_positives} clean invoices wrongly flagged")
    return GateResult(passed=not reasons, reasons=tuple(reasons))
