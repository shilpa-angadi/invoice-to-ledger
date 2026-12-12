"""Command line: parse one invoice, or run the eval gate."""

from __future__ import annotations

import sys

import typer

from invled.data import generate_dataset
from invled.evaluate import run_eval
from invled.gate import check_gate
from invled.ledger import is_balanced, to_ledger
from invled.parse import parse_invoice
from invled.reconcile import reconcile

app = typer.Typer(add_completion=False, help="Parse invoices into validated double-entry ledger postings.")


@app.callback()
def main() -> None:
    """Invoice text -> validated ledger postings."""


@app.command()
def sample(index: int = 0, seed: int = 7) -> None:
    """Print a generated invoice, its parse, its ledger, and the reconciliation."""
    samples = generate_dataset(n=index + 1, seed=seed)
    text = samples[index].text
    typer.echo(text)
    typer.echo("\n--- parsed ---")
    inv = parse_invoice(text)
    if inv is None:
        typer.echo("could not parse (abstained)")
        raise typer.Exit(code=1)
    for e in to_ledger(inv):
        typer.echo(f"  {e.account:<18} Dr {e.debit:>10} Cr {e.credit:>10}")
    rec = reconcile(inv)
    typer.echo(f"  balanced: {is_balanced(to_ledger(inv))}   reconciled: {rec.ok}")
    for issue in rec.issues:
        typer.echo(f"  ISSUE: {issue}")


@app.command()
def eval(check: bool = False) -> None:
    """Measure extraction accuracy and reconciliation detection on held-out invoices."""
    report = run_eval()
    typer.echo(f"invoices:            {report.n}")
    typer.echo(f"coverage (parsed):   {report.coverage:.3f} ({report.n_parsed}/{report.n})")
    typer.echo(
        f"extraction accuracy: {report.extraction_accuracy:.3f} ({report.n_extracted_correct}/{report.n_parsed})"
    )
    typer.echo(f"recon recall:        {report.recon_recall:.3f} ({report.errors_caught}/{report.injected_errors})")
    typer.echo(f"false positives:     {report.false_positives}")
    if check:
        gate = check_gate(report)
        typer.echo(f"GATE: {'PASS' if gate.passed else 'FAIL'}")
        for r in gate.reasons:
            typer.echo(f"  - {r}")
        if not gate.passed:
            sys.exit(1)


if __name__ == "__main__":
    app()
